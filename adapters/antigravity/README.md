# Antigravity Adapter

## Status
Available (plugin manifest, router skill, and UI/UX adapter skill implemented; ready for live Antigravity verification).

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
python scripts/setup_harness.py --harness antigravity
```

### Manual install (Windows) — Copy into `~/.gemini/config/plugins/universal-stack` + set `UNIVERSAL_STACK_ROOT`
Antigravity's plugin scanner expects a real directory under `~/.gemini/config/plugins/` (Windows junctions may be skipped in the `/` menu).

**Windows (PowerShell):**

```powershell
Copy-Item -Recurse -Force "C:\path\to\universal-stack\adapters\antigravity" "$env:USERPROFILE\.gemini\config\plugins\universal-stack"
[Environment]::SetEnvironmentVariable("UNIVERSAL_STACK_ROOT", "C:\path\to\universal-stack", "User")
```

### Option 2: Symlink on macOS / Linux

```bash
ln -s /path/to/universal-stack/adapters/antigravity ~/.gemini/config/plugins/universal-stack
```

## How It Works
- Antigravity discovers `universal-stack-router` and `ui-ux-pro-max` via progressive disclosure (`skills/<name>/SKILL.md`).
- When routing a task, the parent reads `config/stack-registry.json`, `config/routing-rules.json`, and `stacks/<category>/skill-index.json`, then uses `define_subagent` + `invoke_subagent` to launch a fresh-context child:
  - Read-only categories (`research`, `planning`, `documentation`, `security`) use `EnableWriteTools: false`.
  - Script/shell and implementation categories (`data-analytics`, `ui-ux`, `qa`, `devops`, `automation`, `software-engineering`) use `EnableWriteTools: true` with explicit prompt scope boundaries.
