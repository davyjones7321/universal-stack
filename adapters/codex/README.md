# Codex Adapter

## Status
Available (skills and routing contract implemented; ready for live Codex CLI verification).

## Prerequisites
Clone and bootstrap Universal Stack first:

```bash
git clone https://github.com/davyjones7321/universal-stack.git
cd universal-stack
python scripts/install_stacks.py
```

## Install

Run the one-command setup from the `universal-stack` checkout:

```bash
python scripts/setup_harness.py --harness codex
```

Or manually link/copy both skills from `adapters/codex/skills/` into `~/.codex/skills/` so Codex discovers them in any project directory:

**macOS / Linux:**

```bash
mkdir -p ~/.codex/skills
ln -s /path/to/universal-stack/adapters/codex/skills/universal-stack-router ~/.codex/skills/universal-stack-router
ln -s /path/to/universal-stack/adapters/codex/skills/ui-ux-pro-max ~/.codex/skills/ui-ux-pro-max
```

**Windows (PowerShell):**

```powershell
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.codex\skills" | Out-Null
New-Item -ItemType Junction -Path "$env:USERPROFILE\.codex\skills\universal-stack-router" -Target "C:\path\to\universal-stack\adapters\codex\skills\universal-stack-router"
New-Item -ItemType Junction -Path "$env:USERPROFILE\.codex\skills\ui-ux-pro-max" -Target "C:\path\to\universal-stack\adapters\codex\skills\ui-ux-pro-max"
```

If you copy the skill folders instead of linking them, set `UNIVERSAL_STACK_ROOT` in your environment to the bootstrapped `universal-stack` checkout path.

## Running From Another Project
Codex's default sandbox restricts file reads to the current working directory. When starting Codex inside another project folder, pass `--add-dir` pointing to your `universal-stack` checkout:

```bash
codex --add-dir /path/to/universal-stack
```

On Windows PowerShell:

```powershell
codex --add-dir C:\path\to\universal-stack
```

Then invoke `$universal-stack-router <task>`. (Alternatively, you can pass `-c 'sandbox_permissions=["disk-full-read-access"]'`.)

## How It Works
- Codex discovers `universal-stack-router` and `ui-ux-pro-max` via `~/.codex/skills/*/SKILL.md` using progressive disclosure.
- The router resolves `<US_ROOT>`, reads `config/stack-registry.json`, `config/routing-rules.json`, and `stacks/<category>/skill-index.json`, and delegates to a fresh Codex subagent (when subagent tools are enabled) or executes within the category's capability boundary.
