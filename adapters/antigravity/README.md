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

### Option 1: Symlink as a global Antigravity plugin (recommended)
Symlinking keeps `<US_ROOT>` resolvable from any workspace without copying vendor stacks:

**Windows (PowerShell):**

```powershell
New-Item -ItemType SymbolicLink -Path "$env:USERPROFILE\.gemini\config\plugins\universal-stack" -Target "C:\path\to\universal-stack\adapters\antigravity"
```

*(If Windows blocks symlink creation without Developer Mode, use `-ItemType Junction` instead of `SymbolicLink` or run PowerShell as Administrator.)*

**macOS / Linux:**

```bash
ln -s /path/to/universal-stack/adapters/antigravity ~/.gemini/config/plugins/universal-stack
```

### Option 2: Copy + set `UNIVERSAL_STACK_ROOT`
If you copy `adapters/antigravity` into `~/.gemini/config/plugins/universal-stack` (or `.agents/skills/` in a workspace), set `UNIVERSAL_STACK_ROOT` in your environment to the bootstrapped `universal-stack` checkout path so the router can locate `config/` and `stacks/`.

## How It Works
- Antigravity discovers `universal-stack-router` and `ui-ux-pro-max` via progressive disclosure (`skills/<name>/SKILL.md`).
- When routing a task, the parent reads `config/stack-registry.json`, `config/routing-rules.json`, and `stacks/<category>/skill-index.json`, then uses `define_subagent` + `invoke_subagent` to launch a fresh-context child:
  - Read-only categories (`research`, `planning`, `documentation`, `security`) use `EnableWriteTools: false`.
  - Script/shell and implementation categories (`data-analytics`, `ui-ux`, `qa`, `devops`, `automation`, `software-engineering`) use `EnableWriteTools: true` with explicit prompt scope boundaries.
