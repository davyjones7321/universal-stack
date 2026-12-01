# Claude Code Adapter

## Status
Available (plugin structure, capability-scoped subagents, and router skill implemented; ready for live Claude Code verification).

## Prerequisites
Clone and bootstrap Universal Stack first:

```bash
git clone https://github.com/davyjones7321/universal-stack.git
cd universal-stack
python scripts/install_stacks.py
```

## Install / Load

### Option 1: Load via `--plugin-dir` from any project directory
Start Claude Code inside your target project directory with:

```bash
claude --plugin-dir /path/to/universal-stack/adapters/claude-code
```

On Windows PowerShell:

```powershell
claude --plugin-dir C:\Users\DavyJ\Desktop\universal-stack\adapters\claude-code
```

Then invoke `/universal-stack:universal-stack-router <task>`.

### Option 2: Install into user-level `~/.claude/`
If you prefer not to pass `--plugin-dir` on every run, copy or symlink the adapter's `skills/` and `agents/` into `~/.claude/` and set `UNIVERSAL_STACK_ROOT` in your environment to the bootstrapped `universal-stack` checkout path so the router can locate `config/` and `stacks/` from any project directory.

## How It Works
Claude Code enforces subagent tool restrictions statically via YAML frontmatter (`tools:`) in `agents/*.md`. Rather than duplicating 10 specialist agent files, this adapter defines three capability-scoped runners matching `config/stack-registry.json`:

| Subagent | `tools` Frontmatter | Registry Categories |
|---|---|---|
| `specialist-readonly` | `Read, Grep, Glob` | `research`, `planning`, `documentation`, `security` |
| `specialist-runner` | `Read, Grep, Glob, Bash` | `data-analytics`, `ui-ux`, `qa`, `devops`, `automation` |
| `specialist-implementer` | `Read, Edit, Write, Bash, Grep, Glob` | `software-engineering` |

The parent coordinator reads only the selected `SKILL.md` (via `skill-index.json` when available) and passes it verbatim to the matching subagent.
