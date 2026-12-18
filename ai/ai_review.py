import argparse
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
from ai_helper import ask_llm  # noqa: E402

SYSTEM = ("You are a senior Python reviewer. Review ONLY the added lines (+) of this git diff. "
          "List at most 5 real problems as Markdown bullets in this form: "
          "[HIGH|MEDIUM|LOW] file:line - problem - suggested fix. "
          "HIGH means a bug or security problem. "
          "If there are no problems, reply exactly: LGTM - no issues found.")

# Offline rules: simple checks used when no AI token is available
RULES = [
    (r"\beval\(|\bexec\(", "HIGH", "eval/exec on data can run any code"),
    (r"(password|secret|api_key)\s*=\s*['\"]", "HIGH", "hard-coded secret"),
    (r"except\s*:", "MEDIUM", "bare except hides real errors"),
    (r"==\s*None", "LOW", "use 'is None'"),
    (r"\bprint\(", "LOW", "print() left in code; use logging"),
    (r"TODO|FIXME", "LOW", "unfinished work"),
]


def get_diff(base: str) -> str:
    for cmd in (["git", "diff", f"{base}...HEAD", "--", "*.py"],
                ["git", "diff", "HEAD~1", "--", "*.py"]):
        r = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if r.returncode == 0:
            return r.stdout
    return ""


def offline_review(diff: str) -> str:
    issues, file, line_no = [], "?", 0
    for ln in diff.splitlines():
        if ln.startswith("+++ "):
            file = ln[6:] if ln.startswith("+++ b/") else ln[4:]
        elif ln.startswith("@@"):
            m = re.search(r"\+(\d+)", ln)
            line_no = int(m.group(1)) - 1 if m else 0
        elif ln.startswith("+"):
            line_no += 1
            for pattern, sev, msg in RULES:
                if re.search(pattern, ln[1:]):
                    issues.append(f"- [{sev}] {file}:{line_no} - {msg}")
        elif not ln.startswith("-"):
            line_no += 1
    return "\n".join(issues[:5]) if issues else "LGTM - no issues found."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--out", default="reports/ai_review.md")
    ap.add_argument("--fail-on-high", action="store_true")
    a = ap.parse_args()

    diff = get_diff(a.base)
    if not diff.strip():
        text = "No Python changes to review."
    else:
        answer = ask_llm(SYSTEM, diff)
        text = answer if answer else "*(offline mode)*\n\n" + offline_review(diff)

    report = "## AI Code Review\n\n" + text + "\n"
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(report)
    print(report)

    if a.fail_on_high and "[HIGH]" in text:
        print("AI review found HIGH severity issues: failing the build.")
        sys.exit(1)


if __name__ == "__main__":
    main()
