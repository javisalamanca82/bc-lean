"""PreToolUse gate: force a permission prompt before anything leaves the machine.

Covers git push, PR create/merge/review/comment, GitHub API writes, Jira changes through acli,
and Jira/Confluence/Slack MCP write tools. Everything else passes through untouched.
"""
import json
import re
import sys

SHELL_PATTERNS = [
    (r"\bgit\s+push\b", "git push"),
    (r"\bgh\s+pr\s+(create|merge|review|comment|edit|close|ready)\b", "a GitHub PR change"),
    (r"\bgh\s+issue\s+(create|comment|edit|close)\b", "a GitHub issue change"),
    (r"\bgh\s+api\b.*(-X|--method)\s*(POST|PATCH|PUT|DELETE)", "a GitHub API write"),
    # gh api switches to POST by itself when fields or input are given; GraphQL writes are mutations
    (r"\bgh\s+api\b(?!\s+graphql).*\s(-f|-F|--field|--raw-field|--input)\b", "a GitHub API write"),
    (r"\bgh\s+api\s+graphql\b.*\bmutation\b", "a GitHub API write"),
    (r"\bacli\s+jira\b.*\b(transition|edit|create|comment|assign|delete)\b", "a Jira change"),
]
MCP_WRITE = re.compile(
    r"(transitionJiraIssue|editJiraIssue|createJiraIssue|addOrEditJiraIssueComment|"
    r"createConfluenceContent|updateConfluenceContent|executeWrite|executeDestructive|slack_send_message|slack_schedule_message)$"
)


def ask(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "ask",
        "permissionDecisionReason": f"bc-lean: {reason} leaves the machine; confirm it.",
    }}))


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    tool = data.get("tool_name") or ""
    tool_input = data.get("tool_input") or {}
    if tool in ("Bash", "PowerShell"):
        command = tool_input.get("command") or ""
        for pattern, label in SHELL_PATTERNS:
            if re.search(pattern, command, re.I | re.S):
                ask(label)
                return 0
    elif tool.startswith("mcp__") and MCP_WRITE.search(tool):
        ask(tool.split("__")[-1])
    return 0


if __name__ == "__main__":
    sys.exit(main())
