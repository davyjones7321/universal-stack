#!/usr/bin/env python3
"""Link or install Universal Stack harness adapters in one command."""
from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def link_dir(src: Path, dest: Path, *, dry_run: bool = False) -> None:
    """Create a symlink (Unix) or directory junction (Windows) from dest -> src."""
    print(f"link {dest} -> {src}")
    if dry_run:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() or dest.is_symlink():
        if dest.is_symlink() or (platform.system() == "Windows" and dest.is_dir()):
            try:
                dest.rmdir()
            except OSError:
                shutil.rmtree(dest)
        else:
            dest.unlink()
    if platform.system() == "Windows":
        subprocess.run(["cmd", "/c", "mklink", "/J", str(dest), str(src)], check=True, stdout=subprocess.DEVNULL)
    else:
        os.symlink(src, dest, target_is_directory=True)


def copy_dir(src: Path, dest: Path, *, dry_run: bool = False) -> None:
    """Replace dest with a fresh copy of src."""
    print(f"copy {src} -> {dest}")
    if dry_run:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() or dest.is_symlink():
        if dest.is_symlink():
            dest.unlink()
        elif dest.is_dir():
            shutil.rmtree(dest)
        else:
            dest.unlink()
    shutil.copytree(src, dest)


def set_user_env_root(root: Path, *, dry_run: bool = False) -> None:
    """Persist UNIVERSAL_STACK_ROOT on Windows or print shell export on Unix."""
    if platform.system() == "Windows":
        print(f"set user env UNIVERSAL_STACK_ROOT={root}")
        if not dry_run:
            subprocess.run(
                [
                    "powershell",
                    "-NoProfile",
                    "-Command",
                    f"[Environment]::SetEnvironmentVariable('UNIVERSAL_STACK_ROOT', '{root}', 'User')",
                ],
                check=True,
            )
    else:
        print(f'Add to your shell profile: export UNIVERSAL_STACK_ROOT="{root}"')


def setup_codex(*, root: Path = ROOT, home: Path | None = None, dry_run: bool = False) -> None:
    home_dir = home or Path.home()
    skills_dir = home_dir / ".codex" / "skills"
    src_base = root / "adapters" / "codex" / "skills"
    for skill_name in ("universal-stack-router", "ui-ux-pro-max"):
        link_dir(src_base / skill_name, skills_dir / skill_name, dry_run=dry_run)
    set_user_env_root(root, dry_run=dry_run)


def setup_antigravity(*, root: Path = ROOT, home: Path | None = None, dry_run: bool = False) -> None:
    home_dir = home or Path.home()
    dest = home_dir / ".gemini" / "config" / "plugins" / "universal-stack"
    src = root / "adapters" / "antigravity"
    if platform.system() == "Windows":
        copy_dir(src, dest, dry_run=dry_run)
    else:
        link_dir(src, dest, dry_run=dry_run)
    set_user_env_root(root, dry_run=dry_run)


def setup_claude_code(*, root: Path = ROOT, dry_run: bool = False) -> None:
    plugin_dir = root / "adapters" / "claude-code"
    print(f"Run Claude Code with: claude --plugin-dir {plugin_dir}")
    set_user_env_root(root, dry_run=dry_run)


def setup_pi(*, root: Path = ROOT, dry_run: bool = False) -> None:
    cmds = [
        ["pi", "install", "npm:pi-subagent-workflows@0.2.0"],
        ["pi", "install", str(root)],
    ]
    for cmd in cmds:
        print("+", " ".join(cmd))
        if not dry_run:
            subprocess.run(cmd, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--harness",
        required=True,
        choices=["pi", "claude-code", "antigravity", "codex", "all"],
        help="Harness adapter to set up.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Print actions without changing files.")
    args = parser.parse_args()

    targets = ["pi", "claude-code", "antigravity", "codex"] if args.harness == "all" else [args.harness]
    for target in targets:
        print(f"=== Setting up {target} ===")
        if target == "codex":
            setup_codex(dry_run=args.dry_run)
        elif target == "antigravity":
            setup_antigravity(dry_run=args.dry_run)
        elif target == "claude-code":
            setup_claude_code(dry_run=args.dry_run)
        elif target == "pi":
            setup_pi(dry_run=args.dry_run)

    print("Dry run complete." if args.dry_run else "Setup complete.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as exc:
        print(f"Command failed with exit code {exc.returncode}", file=sys.stderr)
        raise SystemExit(exc.returncode)
