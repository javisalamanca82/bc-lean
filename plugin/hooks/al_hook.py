#!/usr/bin/env python3
"""AL compile hooks for Claude Code (cross-platform: Windows, Linux, macOS).

  al_hook.py record   PostToolUse: queue the AL project of an edited .al file
  al_hook.py compile  Stop: compile every queued project, feed errors back to Claude
  al_hook.py build [PATH ...] [--no-analyzers] [--log FILE]
                      Manual compile for /compile: full diagnostics, analyzers from the
                      app's .vscode/settings.json (al.codeAnalyzers), exit 1 on errors

Compiler resolution, first match wins:
  1. AL_COMPILER env var (path to alc / alc.exe)
  2. al-compile on PATH (Linux wrapper; compiles the current directory)
  3. alc from the newest VS Code AL extension (ms-dynamics-smb.al-*)
"""

import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

COMPILE_TIMEOUT = 240
MAX_ERROR_LINES = 40
SKIP_DIRS = {".git", ".alpackages", ".altestrunner", ".snapshots", "node_modules", ".dev"}


def read_input():
    try:
        return json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return {}


def queue_file(data):
    session = re.sub(r"[^A-Za-z0-9_-]", "", str(data.get("session_id") or "default"))
    return Path(tempfile.gettempdir()) / f"al-compile-queue-{session}"


def find_project_root(file_path):
    for directory in Path(file_path).resolve().parents:
        if (directory / "app.json").is_file():
            return directory
    return None


def record(data):
    file_path = (data.get("tool_input") or {}).get("file_path") or ""
    if not file_path.lower().endswith(".al") or not os.path.exists(file_path):
        return 0
    project = find_project_root(file_path)
    if project:
        with open(queue_file(data), "a", encoding="utf-8") as queue:
            queue.write(f"{project}\n")
    return 0


def version_key(path):
    match = re.search(r"ms-dynamics-smb\.al-([\d.]+)", str(path))
    return tuple(int(part) for part in match.group(1).split(".") if part) if match else ()


def find_alc():
    override = os.environ.get("AL_COMPILER")
    if override and Path(override).is_file():
        return override
    exe = "alc.exe" if os.name == "nt" else "alc"
    candidates = []
    for root in (".vscode", ".vscode-insiders", ".vscode-server"):
        ext_dir = Path.home() / root / "extensions"
        if ext_dir.is_dir():
            for ext in ext_dir.glob("ms-dynamics-smb.al-*"):
                candidates += [p for p in ext.joinpath("bin").rglob(exe) if p.is_file()]
    if not candidates:
        return None
    return str(max(candidates, key=version_key))


def package_cache(project):
    # Monorepos vary: an app may keep its own <app>/.alpackages, or share one at the repo root.
    for directory in [project, *project.parents]:
        if (directory / ".alpackages").is_dir():
            return directory / ".alpackages"
        if (directory / ".git").exists():
            break
    return project / ".alpackages"


ANALYZER_DLLS = {
    "${CodeCop}": "Microsoft.Dynamics.Nav.CodeCop.dll",
    "${UICop}": "Microsoft.Dynamics.Nav.UICop.dll",
    "${AppSourceCop}": "Microsoft.Dynamics.Nav.AppSourceCop.dll",
    "${PerTenantExtensionCop}": "Microsoft.Dynamics.Nav.PerTenantExtensionCop.dll",
}
DEFAULT_ANALYZERS = ["${CodeCop}", "${UICop}", "${PerTenantExtensionCop}"]


def load_jsonc(path):
    """Read VS Code-style JSON (comments and trailing commas allowed)."""
    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError:
        return {}
    text = re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/', lambda m: m.group(1) or "", text,
                  flags=re.S)
    text = re.sub(r",(\s*[}\]])", r"\1", text)
    try:
        return json.loads(text)
    except ValueError:
        return {}


def analyzer_args(project, alc):
    """/analyzer arguments matching what VS Code runs for this app."""
    settings = load_jsonc(project / ".vscode" / "settings.json")
    names = settings.get("al.codeAnalyzers") or DEFAULT_ANALYZERS
    bin_dir = Path(alc).parent
    args = []
    for name in names:
        dll = ANALYZER_DLLS.get(name)
        path = bin_dir / dll if dll else Path(name)
        if path.is_file():
            args.append(f"/analyzer:{path}")
    ruleset = settings.get("al.ruleSetPath")
    if ruleset and (project / ruleset).is_file():
        args.append(f"/ruleset:{project / ruleset}")
    return args


def output_path(project):
    """Per-project temp output: every new-pattern app folder is called 'app' or 'test', so the
    folder name alone would make parallel compiles overwrite each other's file."""
    digest = hashlib.sha1(str(project.resolve()).lower().encode()).hexdigest()[:10]
    return Path(tempfile.gettempdir()) / f"al-hook-{project.name}-{digest}.app"


def package_app_id(file):
    """App id from a .app package (NAVX header + zip), or None for protected runtime packages."""
    try:
        data = Path(file).read_bytes()
        start = data.find(b"PK\x03\x04")
        if start < 0:
            return None
        with zipfile.ZipFile(io.BytesIO(data[start:])) as z:
            manifest = z.read("NavxManifest.xml").decode("utf-8", "replace")
        match = re.search(r'<App\s[^>]*\bId="([^"]+)"', manifest)
        return match.group(1).lower() if match else None
    except (OSError, zipfile.BadZipFile, KeyError):
        return None


def refresh_dependent_caches(project, dependents, repo):
    """Copy the freshly built .app into each dependent's package cache, replacing the old copy of
    the same app, so dependents compile against the code just built, not a stale local build."""
    built = output_path(project)
    app_id = (app_info(project).get("id") or "").lower()
    if not built.is_file() or not app_id:
        return []
    refreshed = []
    for rel in dependents:
        cache = repo / rel / ".alpackages"
        if not cache.is_dir():
            cache = package_cache(repo / rel)
        if not cache.is_dir():
            continue
        same_app = [f for f in cache.glob("*.app") if package_app_id(f) == app_id]
        name = same_app[0].name if same_app else f"local-build_{rel.split('/')[0]}.app"
        for old in same_app:
            old.unlink()
        shutil.copyfile(built, cache / name)
        refreshed.append(rel)
    return refreshed


def run_compiler(project, analyzers=False):
    """Return (returncode, output). returncode None means the compiler could not run."""
    if shutil.which("al-compile") and not os.environ.get("AL_COMPILER"):
        cmd = ["al-compile"] + ([] if analyzers else ["--quiet"])
    else:
        alc = find_alc()
        if not alc:
            return None, ("AL compiler not found. Install the VS Code AL extension, "
                          "or set AL_COMPILER to the full path of alc.")
        out_file = output_path(project)
        cmd = [alc, f"/project:{project}", f"/packagecachepath:{package_cache(project)}",
               f"/out:{out_file}"]
        if analyzers:
            cmd += analyzer_args(project, alc)
    try:
        result = subprocess.run(cmd, cwd=project, capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=COMPILE_TIMEOUT)
    except subprocess.TimeoutExpired:
        return None, f"Compilation timed out after {COMPILE_TIMEOUT}s."
    return result.returncode, (result.stdout or "") + (result.stderr or "")


def compile_project(project):
    """Hook compile: errors only, no analyzers. Return (ok, error_text)."""
    returncode, output = run_compiler(project)
    if returncode == 0:
        return True, ""
    if returncode is None:
        return False, output
    errors = [line for line in output.splitlines() if re.search(r"\berror\b", line, re.I)]
    lines = errors or output.strip().splitlines()
    text = "\n".join(lines[:MAX_ERROR_LINES])
    if len(lines) > MAX_ERROR_LINES:
        text += f"\n... {len(lines) - MAX_ERROR_LINES} more"
    return False, text


def app_info(project):
    try:
        return json.loads((project / "app.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}


def dependents_of(project):
    """Other apps in the same repo that declare a dependency on this project's app id."""
    app_id = (app_info(project).get("id") or "").lower()
    repo = next((d for d in [project, *project.parents] if (d / ".git").exists()), None)
    if not app_id or not repo:
        return []
    found = []
    for dirpath, dirnames, filenames in os.walk(repo):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        if "app.json" in filenames and Path(dirpath) != project:
            deps = app_info(Path(dirpath)).get("dependencies") or []
            if any((dep.get("id") or dep.get("appId") or "").lower() == app_id for dep in deps):
                found.append(Path(dirpath).relative_to(repo).as_posix())
    return sorted(found)


def acquire_lock(queue):
    """Exclusive per-session lock: when two plugins ship this hook, only one compiles.
    A rename is not enough on Windows (two concurrent renames of one file can both succeed)."""
    lock = queue.with_name(queue.name + ".lock")
    try:
        if time.time() - lock.stat().st_mtime > COMPILE_TIMEOUT + 60:
            lock.unlink(missing_ok=True)
    except OSError:
        pass
    try:
        os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        return lock
    except OSError:
        return None


def compile_queued(data):
    queue = queue_file(data)
    if not queue.is_file():
        return 0
    lock = acquire_lock(queue)
    if not lock:
        return 0
    try:
        return compile_locked(data, queue)
    finally:
        lock.unlink(missing_ok=True)


def compile_locked(data, queue):
    if not queue.is_file():
        return 0
    projects = sorted({line.strip() for line in queue.read_text(encoding="utf-8").splitlines()
                       if line.strip()})
    queue.unlink(missing_ok=True)

    failures, notes = [], []
    for project_dir in projects:
        project = Path(project_dir)
        if not project.is_dir():
            continue
        name = app_info(project).get("name") or project.name
        ok, errors = compile_project(project)
        if not ok:
            failures.append((project_dir, name, errors))
            continue
        dependents = dependents_of(project)
        if dependents:
            notes.append(f"AL compiled OK: {name}. Dependents not compiled by the hook: "
                         f"{', '.join(dependents)}")

    if not failures:
        if notes:
            print(json.dumps({"systemMessage": "\n".join(notes)}))
        return 0

    report = "\n\n".join(f"AL compilation FAILED: {name}\n{errors}" for _, name, errors in failures)

    # Already continuing because of this hook: report once more to the user and stop,
    # instead of waking Claude again and looping on errors it cannot fix.
    if data.get("stop_hook_active"):
        print(json.dumps({"systemMessage": report + "\n\nStill failing after one fix attempt."}))
        return 0

    # Re-queue the failures so the next stop re-checks them even if the fix is elsewhere.
    with open(queue, "a", encoding="utf-8") as q:
        q.writelines(f"{project_dir}\n" for project_dir, _, _ in failures)
    print(report + "\n\nFix the above compilation errors.", file=sys.stderr)
    return 2


def build(argv):
    """Manual compile with analyzers; prints every diagnostic and a summary per app."""
    analyzers, log_file, paths = True, None, []
    args = iter(argv)
    for arg in args:
        if arg == "--no-analyzers":
            analyzers = False
        elif arg == "--log":
            log_file = next(args, None)
        else:
            paths.append(arg)
    projects = []
    for raw in paths or ["."]:
        path = Path(raw).resolve()
        project = path if (path / "app.json").is_file() else find_project_root(path / "x.al")
        if not project:
            print(f"No app.json at or above {path}", file=sys.stderr)
            return 1
        if project not in projects:
            projects.append(project)

    report, failed = [], False
    for project in projects:
        name = app_info(project).get("name") or project.name
        returncode, output = run_compiler(project, analyzers)
        lines = output.strip().splitlines()
        errors = [l for l in lines if re.search(r"\berror\s+[A-Z]+\d+", l)]
        warnings = [l for l in lines if re.search(r"\bwarning\s+[A-Z]+\d+", l)]
        ok = returncode == 0
        failed |= not ok
        status = "OK" if ok else "FAILED"
        report.append(f"== {name} ({project}): {status} - {len(errors)} errors, "
                      f"{len(warnings)} warnings")
        report += errors + warnings
        if not ok and not errors:
            report += lines[-MAX_ERROR_LINES:]
        if not ok:
            continue
        if output_path(project).is_file():
            report.append(f"Output: {output_path(project)}")
        compiled = {p.resolve() for p in projects}
        repo = next((d for d in [project, *project.parents] if (d / ".git").exists()), project)
        all_dependents = dependents_of(project)
        refreshed = refresh_dependent_caches(project, all_dependents, repo)
        if refreshed:
            report.append(f"Symbols refreshed in: {', '.join(refreshed)}")
        dependents = [d for d in all_dependents if (repo / d).resolve() not in compiled]
        if dependents:
            report.append(f"Dependents not compiled: {', '.join(dependents)}")
    text = "\n".join(report)
    print(text)
    if log_file:
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
        Path(log_file).write_text(text + "\n", encoding="utf-8")
    return 1 if failed else 0


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "build":
        return build(sys.argv[2:])
    data = read_input()
    if mode == "record":
        return record(data)
    if mode == "compile":
        return compile_queued(data)
    print(f"usage: {Path(sys.argv[0]).name} record|compile|build", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
