#!/usr/bin/env python3
"""Check Universal Stack core config, bootstrapped stacks, and optional CLI runtimes."""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CORE_FILES = [
    "config/stack-registry.json",
    "config/routing-rules.json",
    "config/sources.lock.json",
    "config/harnesses.json",
    "config/result-contract.schema.json",
]

REQUIRED_TOOLS = ["git", "python"]
OPTIONAL_TOOLS = {
    "pi": "Pi harness CLI",
    "claude": "Claude Code harness CLI",
    "codex": "Codex harness CLI",
    "openspec": "Planning stack (openspec) CLI",
    "bsk": "Automation stack (browserskill) CLI",
    "uv": "Security stack (supply-chain-risk-auditor collector)",
    "gh": "GitHub CLI (higher rate limits for security collector)",
}


def run_doctor(root: Path = ROOT) -> dict:
    """Inspect core files, installed stacks, and available CLIs; return structured report."""
    core_missing = [rel for rel in CORE_FILES if not (root / rel).is_file()]
    registry_path = root / "config" / "stack-registry.json"

    stacks_report: list[dict] = []
    if registry_path.is_file():
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
        for cat in registry.get("categories", []):
            cid = cat["id"]
            roots = cat.get("skill_roots") or []
            missing_roots = [r for r in roots if not (root / r).exists()]
            licenses_dir = root / "stacks" / cid / "licenses"
            license_count = len(list(licenses_dir.iterdir())) if licenses_dir.is_dir() else 0
            index_file = root / "stacks" / cid / "skill-index.json"
            index_count: int | None = None
            if index_file.is_file():
                try:
                    index_count = len(json.loads(index_file.read_text(encoding="utf-8")).get("skills", []))
                except json.JSONDecodeError:
                    index_count = -1
            stacks_report.append({
                "id": cid,
                "ok": len(missing_roots) == 0 and license_count > 0,
                "missing_roots": missing_roots,
                "license_files": license_count,
                "indexed_skills": index_count,
            })

    state_file = root / ".stack-install-state.json"
    install_state_ok = state_file.is_file()

    tools_report = {
        "required": {name: shutil.which(name) is not None for name in REQUIRED_TOOLS},
        "optional": {
            name: {"available": shutil.which(name) is not None, "purpose": purpose}
            for name, purpose in OPTIONAL_TOOLS.items()
        },
    }

    ok = (
        len(core_missing) == 0
        and len(stacks_report) > 0
        and all(item["ok"] for item in stacks_report)
        and all(tools_report["required"].values())
    )

    return {
        "ok": ok,
        "root": str(root),
        "core_missing": core_missing,
        "install_state_present": install_state_ok,
        "stacks": stacks_report,
        "tools": tools_report,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    args = parser.parse_args()

    report = run_doctor(ROOT)
    if args.json:
        print(json.dumps(report, indent=2))
        return 0 if report["ok"] else 1

    print(f"Universal Stack Doctor ({report['root']})")
    print(f"Core configs: {'OK' if not report['core_missing'] else 'MISSING ' + ', '.join(report['core_missing'])}")
    print(f"Install state (.stack-install-state.json): {'present' if report['install_state_present'] else 'missing'}")
    print("\nStacks:")
    for item in report["stacks"]:
        status = "OK" if item["ok"] else "MISSING"
        idx = item["indexed_skills"] if item["indexed_skills"] is not None else "no index"
        print(f"  - {item['id']:22s} {status:7s} | licenses={item['license_files']} | index={idx}")
        if item["missing_roots"]:
            print(f"      missing roots: {', '.join(item['missing_roots'])}")

    print("\nRequired tools:")
    for name, present in report["tools"]["required"].items():
        print(f"  - {name:10s} {'OK' if present else 'MISSING'}")

    print("\nOptional harness & stack CLIs:")
    for name, info in report["tools"]["optional"].items():
        state = "OK" if info["available"] else "not found"
        print(f"  - {name:10s} {state:9s} ({info['purpose']})")

    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
