#!/usr/bin/env python3
"""Import explicitly selected, pinned upstream stack paths using Git sparse-checkout."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "config" / "sources.lock.json"
REGISTRY = ROOT / "config" / "stack-registry.json"
CACHE = ROOT / ".cache" / "upstream"
STATE_FILE = ROOT / ".stack-install-state.json"


def run(args: list[str], *, cwd: Path | None = None, dry_run: bool = False) -> None:
    print("+", " ".join(args))
    if not dry_run:
        subprocess.run(args, cwd=cwd, check=True)


def ensure_checkout(source: dict, dry_run: bool) -> Path:
    checkout = CACHE / source["id"]
    if checkout.exists() and not (checkout / ".git").exists():
        print(f"remove incomplete cache {checkout}")
        if not dry_run:
            shutil.rmtree(checkout)
    if not checkout.exists():
        if not dry_run:
            checkout.parent.mkdir(parents=True, exist_ok=True)
        run(["git", "clone", "--filter=blob:none", "--no-checkout", source["url"], str(checkout)], dry_run=dry_run)
    run(["git", "fetch", "--depth", "1", "origin", source["commit"]], cwd=checkout, dry_run=dry_run)
    run(["git", "sparse-checkout", "init", "--cone"], cwd=checkout, dry_run=dry_run)
    run(["git", "sparse-checkout", "set", *source["sparse_paths"]], cwd=checkout, dry_run=dry_run)
    run(["git", "checkout", "--detach", source["commit"]], cwd=checkout, dry_run=dry_run)
    return checkout


def copy_source(checkout: Path, source_path: str, destination: Path, dry_run: bool) -> None:
    src = checkout / source_path
    print(f"copy {src} -> {destination}")
    if dry_run:
        return
    if not src.exists():
        raise FileNotFoundError(f"Expected upstream path missing: {src}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.is_dir():
        shutil.rmtree(destination)
    elif destination.exists():
        destination.unlink()
    if src.is_dir():
        shutil.copytree(src, destination)
    else:
        shutil.copy2(src, destination)


def parse_skill_frontmatter(skill_md: Path) -> dict[str, str]:
    """Extract name and description from a SKILL.md YAML frontmatter block."""
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {"name": skill_md.parent.name, "description": ""}

    meta: dict[str, str] = {}
    i = 1
    while i < len(lines):
        line = lines[i]
        if line.strip() == "---":
            break
        if ":" in line and not line[0].isspace():
            key, val = line.split(":", 1)
            key = key.strip()
            val = val.strip()
            if val in (">-", ">", "|-", "|"):
                block_lines: list[str] = []
                i += 1
                while i < len(lines) and (lines[i].startswith((" ", "\t")) or lines[i].strip() == ""):
                    if lines[i].strip() == "---":
                        i -= 1
                        break
                    block_lines.append(lines[i].strip())
                    i += 1
                val = " ".join(part for part in block_lines if part)
            else:
                val = val.strip("\"'")
            if key in ("name", "description"):
                meta[key] = val
        i += 1

    meta.setdefault("name", skill_md.parent.name)
    meta.setdefault("description", "")
    return meta


def write_skill_index(category: dict, *, root: Path = ROOT, dry_run: bool = False) -> Path:
    """Write a lightweight per-category skill index for already-installed vendor roots."""
    roots = category.get("skill_roots")
    if roots is None:
        single = category.get("skills_root")
        roots = [single] if single else []

    entries: list[dict[str, str]] = []
    for rel_root in roots:
        base = root / rel_root
        if not base.exists():
            continue
        for skill_md in sorted(base.rglob("SKILL.md")):
            meta = parse_skill_frontmatter(skill_md)
            entries.append({
                "name": meta["name"],
                "description": meta["description"],
                "path": skill_md.relative_to(root).as_posix(),
            })

    index_path = root / "stacks" / category["id"] / "skill-index.json"
    print(f"index {index_path} ({len(entries)} skills)")
    if not dry_run:
        index_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"version": 1, "category": category["id"], "skills": entries}
        tmp = index_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        tmp.replace(index_path)
    return index_path


def merge_install_state(state_path: Path, selected: set[str], new_entries: list[dict]) -> dict:
    """Merge newly installed stack records into existing install state."""
    existing: list[dict] = []
    if state_path.exists():
        data = json.loads(state_path.read_text(encoding="utf-8"))
        existing = [item for item in data.get("installed", []) if item.get("stack") not in selected]
    state = {"version": 1, "installed": existing + new_entries}
    tmp = state_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    tmp.replace(state_path)
    return state


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stack", action="append", help="Stack id to install; repeatable. Default: all.")
    parser.add_argument("--dry-run", action="store_true", help="Print actions without changing files.")
    parser.add_argument("--index-only", action="store_true", help="Regenerate skill-index.json from installed stacks without fetching.")
    args = parser.parse_args()

    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    categories_by_id = {item["id"]: item for item in registry["categories"]}
    known = set(categories_by_id)
    selected = set(args.stack or known)
    unknown = selected - known
    if unknown:
        parser.error("Unknown stack id(s): " + ", ".join(sorted(unknown)))

    if not args.index_only:
        new_entries: list[dict] = []
        for source in lock["repositories"]:
            destinations = [d for d in source["destinations"] if d["stack"] in selected]
            if not destinations:
                continue
            checkout = ensure_checkout(source, args.dry_run)
            for item in destinations:
                stack_root = ROOT / "stacks" / item["stack"]
                copy_source(checkout, item["source"], stack_root / item["target"], args.dry_run)
                license_path = source.get("license_path")
                if license_path:
                    copy_source(
                        checkout,
                        license_path,
                        stack_root / "licenses" / f'{source["id"]}-{Path(license_path).name}',
                        args.dry_run,
                    )
                new_entries.append({
                    "source": source["id"], "commit": source["commit"],
                    "stack": item["stack"], "path": item["target"]
                })

        if not args.dry_run:
            merge_install_state(STATE_FILE, selected, new_entries)

    for stack_id in sorted(selected):
        write_skill_index(categories_by_id[stack_id], root=ROOT, dry_run=args.dry_run)

    if args.dry_run:
        print("Dry run complete.")
    elif args.index_only:
        print("Skill indexes regenerated.")
    else:
        print("Selected stacks imported.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as exc:
        print(f"Command failed with exit code {exc.returncode}", file=sys.stderr)
        raise SystemExit(exc.returncode)
