"""Validate phase 1/2 artifacts; --pre-refactor also checks untouched sources."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[1]
PROJECTS = ["code-smells-project", "ecommerce-api-legacy", "task-manager-api"]
BASE = "6d1ce6248c3e956801010a89d8bdaab48029bf30"


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def skill_files(project):
    folder = ROOT / project / ".agents/skills/refactor-arch"
    return {p.relative_to(folder).as_posix(): p.read_bytes()
            for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pre-refactor", action="store_true")
    args = parser.parse_args()
    original = skill_files(PROJECTS[0])
    require(len(original) == 7, "Expected SKILL.md, five references and inventory.py")
    for name, content in original.items():
        if name.endswith(".md"):
            text = content.decode("utf-8")
            for target in re.findall(r"\]\(([^)]+)\)", text):
                if "://" not in target:
                    require((ROOT / PROJECTS[0] / ".agents/skills/refactor-arch" /
                             Path(name).parent / target.split("#")[0]).is_file(),
                            f"Broken skill link: {name}: {target}")
    catalogue = original["references/anti-patterns.md"].decode("utf-8")
    playbook = original["references/refactoring-playbook.md"].decode("utf-8")
    require(len(re.findall(r"^\| AP-\d{2} \|", catalogue, re.M)) == 14, "Catalogue count")
    require(len(re.findall(r"^## T\d{2}", playbook, re.M)) == 14, "Playbook count")
    total = 0
    order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    for number, project in enumerate(PROJECTS, 1):
        require(skill_files(project) == original, f"Skill copy differs: {project}")
        inv = json.loads((ROOT / f"reports/evidence/inventory-project-{number}.json").read_text(encoding="utf-8"))
        require(inv["base_commit"] == BASE, "Unexpected baseline")
        require(len(inv["files"]) == inv["source_files"], "Source file count")
        require(sum(f["lines"] for f in inv["files"]) == inv["physical_lines"], "Line count")
        lengths = {}
        for item in inv["files"]:
            path = f'{project}/{item["path"]}'
            data = subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)
            # Git normalizes CRLF in text files, while the inventory hashes the checkout bytes.
            baseline_lines = data.decode("utf-8-sig").splitlines()
            require(len(baseline_lines) == item["lines"], f"Baseline line count: {path}")
            lengths[path] = len(baseline_lines)
            if args.pre_refactor:
                current = (ROOT / path).read_bytes()
                require(hashlib.sha256(current).hexdigest() == item["sha256"], f"Changed source: {path}")
                require(current.decode("utf-8-sig").splitlines() == baseline_lines, f"Differs from base: {path}")
        audit = (ROOT / f"reports/audit-project-{number}.md").read_text(encoding="utf-8")
        findings = re.findall(r"^### (P\d-\d{2}) — \[(CRITICAL|HIGH|MEDIUM|LOW)\]", audit, re.M)
        require(len(findings) >= 5, "Too few findings")
        require([order[s] for _, s in findings] == sorted(order[s] for _, s in findings), "Severity order")
        require(len({f[0] for f in findings}) == len(findings), "Duplicate IDs")
        require(any(s in ("CRITICAL", "HIGH") for _, s in findings), "Missing important finding")
        counts = [sum(sev == key for _, sev in findings) for key in order]
        expected_row = "| " + " | ".join(map(str, counts + [len(findings)])) + " |"
        require(expected_row in audit, "Audit severity totals differ")
        for initial in range(1, 6):
            require(f"| M{number}-{initial:02d} | P{number}-" in audit, "Missing initial mapping")
        pattern = r"/blob/" + BASE + r"/([^#)]+)#L(\d+)(?:-L(\d+))?"
        evidence = re.findall(pattern, audit)
        require(len(evidence) >= len(findings), "Insufficient source references")
        for path, start, end in evidence:
            require(path in lengths, f"Source not inventoried: {path}")
            require(1 <= int(start) <= int(end or start) <= lengths[path], f"Invalid evidence lines: {path}")
        require("Fase 3 não iniciada" in audit, "Gate state missing")
        total += len(findings)
        print(f"PASS {project}: {inv['source_files']} sources / {inv['physical_lines']} lines / {len(findings)} findings; identical skill; references valid")
    print(f"PASS total: {total} findings; 14 catalogue patterns; 14 transformations; 3 identical skill copies")
    if args.pre_refactor:
        print("PASS pre-refactor: all original application sources unchanged")
    print("Scope: artifact consistency only; no application boot or endpoint tests executed")


if __name__ == "__main__":
    main()
