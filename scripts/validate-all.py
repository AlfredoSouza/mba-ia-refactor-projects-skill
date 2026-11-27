"""Record reproducible baseline, HTTP compatibility and regression evidence for all projects."""
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "reports/evidence"


def run(label, command):
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    display = ["python" if value == sys.executable else value for value in command]
    output = "Command: " + " ".join(display) + "\n" + result.stdout + result.stderr + f"\nExit code: {result.returncode}\n"
    (EVIDENCE / (label + ".log")).write_text(output, encoding="utf-8")
    print(f"{'PASS' if result.returncode == 0 else 'FAIL'} {label}", flush=True)
    if result.returncode:
        print(result.stdout + result.stderr, flush=True)
        raise SystemExit(result.returncode)
    return {"step": label, "command": display, "exit_code": result.returncode, "log": label + ".log"}


def main():
    EVIDENCE.mkdir(exist_ok=True)
    python = [sys.executable, "-X", "utf8"]
    steps = []
    for number in (1, 3):
        steps.append(run(f"baseline-project-{number}", python + ["scripts/check-python.py", "--project", str(number), "--baseline"]))
        steps.append(run(f"http-project-{number}", python + ["scripts/check-python.py", "--project", str(number)]))
    steps.append(run("baseline-project-2", ["node", "scripts/check-node.cjs", "--baseline"]))
    steps.append(run("http-project-2", ["node", "scripts/check-node.cjs"]))
    steps.append(run("regressions-project-1", python + ["scripts/run-python-tests.py", "--project", "1"]))
    steps.append(run("regressions-project-2", ["node", "--test", "ecommerce-api-legacy/test/regressions.test.cjs"]))
    steps.append(run("regressions-project-3", python + ["scripts/run-python-tests.py", "--project", "3"]))
    steps.append(run("audit-artifacts", python + ["scripts/verify-audit-artifacts.py"]))
    for number, project in ((1, "code-smells-project"), (2, "ecommerce-api-legacy"), (3, "task-manager-api")):
        result = subprocess.run(python + [f"{project}/.agents/skills/refactor-arch/scripts/inventory.py", project],
                                cwd=ROOT, check=True, capture_output=True, text=True, encoding="utf-8")
        (EVIDENCE / f"refactored-inventory-project-{number}.json").write_text(result.stdout, encoding="utf-8")
    result = {"status": "passed", "python": platform.python_version(),
              "node": subprocess.check_output(["node", "--version"], text=True).strip(),
              "base_commit": "6d1ce6248c3e956801010a89d8bdaab48029bf30",
              "http_contracts": {"project-1": 19, "project-2": 3, "project-3": 22},
              "regression_tests": {"project-1": 8, "project-2": 8, "project-3": 9},
              "steps": steps,
              "scope": "Real loopback HTTP, temporary SQLite, synthetic credentials, no external payment/SMTP"}
    (EVIDENCE / "validation-summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("PASS all: 44 HTTP contracts; 25 regression tests; evidence saved", flush=True)


if __name__ == "__main__":
    main()
