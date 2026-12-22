"""Take screenshots of Business Central web client pages in a LOCAL container.

Run through bc_screenshots.ps1, which decrypts the user's credential file into BC_SHOT_USER /
BC_SHOT_PASS for this process only. This script never prints or writes the password.

    python bc_screenshots.py --spec shots.json --out <dir>          # take the shots in the spec
    python bc_screenshots.py --check --base-url http://<container>/BC/ --out <dir>   # login page only

Spec (JSON):
{
  "baseUrl": "http://saas284cz/BC/",          # the container's web client
  "company": "CRONUS International Ltd.",     # optional; URL-encoded for you
  "viewport": [1600, 900],                    # optional
  "waitMs": 5000,                             # optional settle time after each navigation
  "shots": [
    {"name": "customer-card", "page": 21, "filter": "'No.' IS '10000'"},
    {"name": "setup", "page": 50100, "waitMs": 8000,
     "steps": [{"click": "text=Process"}]}     # optional clicks before the shot (best effort)
  ]
}

Exit codes: 0 all shots taken; 1 some shots failed; 2 setup missing (Playwright, credentials,
container unreachable). Output: one line per file written, and errors — nothing else.
"""
import argparse
import json
import os
import sys
import time
import urllib.parse
from pathlib import Path


def fail(msg: str, code: int = 2) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def shot_url(base: str, company: str | None, shot: dict) -> str:
    params = {}
    if company:
        params["company"] = company
    if "page" in shot:
        params["page"] = str(shot["page"])
    if shot.get("filter"):
        params["filter"] = shot["filter"]
    if shot.get("bookmark"):
        params["bookmark"] = shot["bookmark"]
    query = urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
    return base + ("?" + query if query else "")


def login_if_needed(page) -> None:
    """Fill the NavUserPassword sign-in form if the container shows it."""
    user_box = page.locator("input[name='UserName'], #UserName")
    if user_box.count() == 0:
        return
    user = os.environ.get("BC_SHOT_USER")
    password = os.environ.get("BC_SHOT_PASS")
    if not user or not password:
        fail("sign-in form shown but BC_SHOT_USER / BC_SHOT_PASS are not set (run through bc_screenshots.ps1)")
    user_box.first.fill(user)
    page.locator("input[name='Password'], #Password").first.fill(password)
    page.locator("#submitButton, button[type='submit'], input[type='submit']").first.click()
    page.wait_for_load_state("load")


def click_in_any_frame(page, selector: str, timeout_ms: int = 5000) -> bool:
    deadline = time.time() + timeout_ms / 1000
    while time.time() < deadline:
        for frame in page.frames:
            loc = frame.locator(selector)
            if loc.count() > 0:
                loc.first.click()
                return True
        time.sleep(0.25)
    return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec")
    ap.add_argument("--out", required=True)
    ap.add_argument("--check", action="store_true", help="screenshot the sign-in page only")
    ap.add_argument("--base-url")
    args = ap.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        fail("Playwright is not installed: pip install playwright (uses the installed Edge, no browser download)")

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    if args.check:
        spec = {"baseUrl": args.base_url, "shots": []}
    else:
        if not args.spec:
            fail("--spec is required unless --check")
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    base = spec.get("baseUrl") or fail("baseUrl missing")
    if not base.endswith("/"):
        base += "/"
    host = urllib.parse.urlparse(base).hostname or ""
    if any(h in host for h in ("businesscentral.dynamics.com", "dynamics.com")):
        fail("baseUrl points at an online environment; screenshots are for the local container only")

    width, height = spec.get("viewport", [1600, 900])
    default_wait = int(spec.get("waitMs", 5000))
    failures = 0

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="msedge", headless=True)
        except Exception:
            browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": width, "height": height}, ignore_https_errors=True)
        page = context.new_page()
        try:
            page.goto(base, wait_until="load", timeout=60000)
        except Exception as e:
            fail(f"container not reachable at {base}: {type(e).__name__}")

        if args.check:
            target = out / "check-signin-page.png"
            page.screenshot(path=str(target))
            print(target)
            browser.close()
            return 0

        login_if_needed(page)
        for shot in spec.get("shots", []):
            name = shot.get("name") or f"page-{shot.get('page', 'x')}"
            try:
                page.goto(shot_url(base, spec.get("company"), shot), wait_until="load", timeout=60000)
                login_if_needed(page)
                page.wait_for_timeout(int(shot.get("waitMs", default_wait)))
                for step in shot.get("steps", []):
                    if "click" in step and not click_in_any_frame(page, step["click"]):
                        print(f"WARN {name}: could not click {step['click']}", file=sys.stderr)
                    page.wait_for_timeout(int(step.get("waitMs", 2000)))
                target = out / f"{name}.png"
                page.screenshot(path=str(target), full_page=bool(shot.get("fullPage", False)))
                print(target)
            except Exception as e:
                failures += 1
                print(f"ERROR {name}: {type(e).__name__}: {str(e).splitlines()[0][:200]}", file=sys.stderr)
        browser.close()
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
