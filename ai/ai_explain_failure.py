import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from ai_helper import ask_llm  # noqa: E402

SYSTEM = ("You are a CI assistant helping a software engineering student. "
          "Read the pytest output and reply in Markdown with exactly four parts: "
          "1. Failed test(s) 2. Root cause (file and line) "
          "3. Suggested fix (code) 4. Confidence (High/Medium/Low). "
          "Use at most 150 words. Do not invent files or functions that are not in the log.")


def failure_section(log: str) -> str:
    """Keep only the useful part of the log: FAILURES ... short test summary."""
    start = log.find("= FAILURES =")
    return log[start:] if start != -1 else log[-4000:]


def offline_summary(log: str) -> str:
    failed = [ln for ln in log.splitlines() if ln.startswith(("FAILED", "ERROR"))]
    errors = [ln for ln in log.splitlines() if ln.startswith("E ")][:6]
    if not failed:
        return "No failed tests found in the log."
    return ("**Failed test(s):**\n" + "\n".join(f"- `{f}`" for f in failed) +
            "\n\n**Error lines:**\n```\n" + "\n".join(errors) + "\n```")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("--out", default="reports/ai_failure_report.md")
    a = ap.parse_args()

    if not os.path.exists(a.log):
        text = ("No test log found. The pipeline failed **before** the tests ran: "
                "check the Setup or Lint stage output.")
    else:
        with open(a.log, encoding="utf-8", errors="replace") as f:
            log = f.read()
        part = failure_section(log)
        answer = ask_llm(SYSTEM, part)
        text = answer if answer else "*(offline mode)*\n\n" + offline_summary(log)

    report = "## AI Failure Explanation\n\n" + text + "\n"
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(report)
    print(report)


if __name__ == "__main__":
    main()
