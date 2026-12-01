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


def run(args: list[str], *, cwd: Path | None = None, dry_run: bool = False) -> None:
    print("+", " ".join(args))
    if not dry_run:
        subprocess.run(args, cwd=cwd, check=True)


def ensure_checkout(source: dict, dry_run: bool) -> Path:
    checkout = CACHE / source["id"]
    if not checkout.exists():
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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stack", action="append", help="Stack id to install; repeatable. Default: all.")
    parser.add_argument("--dry-run", action="store_true", help="Print actions without changing files.")
    args = parser.parse_args()

    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    known = {item["id"] for item in registry["categories"]}
    selected = set(args.stack or known)
    unknown = selected - known
    if unknown:
        parser.error("Unknown stack id(s): " + ", ".join(sorted(unknown)))

    state = {"version": 1, "installed": []}
    for source in lock["repositories"]:
        destinations = [d for d in source["destinations"] if d["stack"] in selected]
        if not destinations:
            continue
        checkout = ensure_checkout(source, args.dry_run)
        for item in destinations:
            stack_root = ROOT / "stacks" / item["stack"]
            copy_source(checkout, item["source"], stack_root / item["target"], args.dry_run)
            license_path = source.get("license_path")
            if license_path and (checkout / license_path).exists():
                copy_source(checkout, license_path, stack_root / "licenses" / f'{source["id"]}-{Path(license_path).name}', args.dry_run)
            state["installed"].append({
                "source": source["id"], "commit": source["commit"],
                "stack": item["stack"], "path": item["target"]
            })

    if not args.dry_run:
        (ROOT / ".stack-install-state.json").write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    print("Dry run complete." if args.dry_run else "Selected stacks imported.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as exc:
        print(f"Command failed with exit code {exc.returncode}", file=sys.stderr)
        raise SystemExit(exc.returncode)
