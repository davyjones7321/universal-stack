# Universal Stack

A curated, harness-adaptable collection of independent specialist agent stacks, coordinated by a small routing layer.

Universal Stack does **not** discover or install new skills dynamically at runtime. You choose the stacks in `config/stack-registry.json`; the explicit bootstrap script fetches only those pinned upstream paths. Each upstream stack remains in its own directory and its instructions are not rewritten.

## Categories

> **Note:** I do not own any of the upstream repositories, plugins, or skills listed below. All credit belongs to their respective authors—check their repositories directly for full documentation, licenses, and future reference.

1. Software Engineering — [Pstack](https://github.com/michael-denyer/pstack-claude)
2. Research & Investigation — [Research Methodology](https://github.com/magnus919/agent-skills)
3. Planning & Specification — [OpenSpec](https://github.com/Fission-AI/OpenSpec)
4. Data & Analytics — [ajrcre Data Analysis Skills](https://github.com/ajrcre/data-analysis-skills)
5. Writing & Documentation — [Technical Documentation](https://github.com/magnus919/agent-skills)
6. UI/UX & Design — [UI/UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)
7. Testing & Quality Assurance — [QA Skills](https://github.com/petrkindlmann/qa-skills)
8. Security & Auditing — [Trail of Bits Skills](https://github.com/trailofbits/skills)
9. DevOps & Infrastructure — [Ops Engineering Skills](https://github.com/selvarajmurugesan90/ops-engineering-skills)
10. Automation & Operations — [BrowserSkill](https://github.com/Tencent/BrowserSkill)

## Bootstrap

Requirements: Git and Python 3.10+.

```bash
python scripts/install_stacks.py
```

Install one stack with `python scripts/install_stacks.py --stack research`. Preview with `python scripts/install_stacks.py --dry-run`.

The installer uses sparse checkouts at pinned commit SHAs. It does not install browser extensions, browser daemons, OpenSpec CLI, or other system-level runtimes. Those remain opt-in.

## Pi

Clone and bootstrap the repository first:

```bash
git clone https://github.com/davyjones7321/universal-stack.git
cd universal-stack
python scripts/install_stacks.py
pi install npm:pi-subagent-workflows@0.2.0
pi install "$PWD"
```

Once bootstrapped and installed, you can start Pi from **any** target project directory and invoke `/skill:universal-stack-router`. The router resolves `config/` and `stacks/` from the Universal Stack checkout root. The Pi adapter uses `pi-subagent-workflows` to create fresh child contexts. The separate install command is intentional: Pi does not install or modify dependencies for a local-path package. Review third-party Pi packages before installation; extensions execute with your user permissions.

## Claude Code

After bootstrapping (`python scripts/install_stacks.py`), load the Claude Code plugin from any target project directory:

```bash
claude --plugin-dir /path/to/universal-stack/adapters/claude-code
```

Invoke `/universal-stack:universal-stack-router <task>`. See [Claude Code adapter](adapters/claude-code/README.md) for user-level installation options.

## Antigravity

After bootstrapping (`python scripts/install_stacks.py`), run `python scripts/setup_harness.py --harness antigravity` (or copy `adapters/antigravity` into `~/.gemini/config/plugins/universal-stack` and set `UNIVERSAL_STACK_ROOT`). See [Antigravity adapter](adapters/antigravity/README.md).

## Codex

After bootstrapping (`python scripts/install_stacks.py`), run `python scripts/setup_harness.py --harness codex`. When launching Codex from another project folder, pass `--add-dir <path-to-universal-stack>` so Codex's sandbox can read `config/` and `stacks/`, then invoke `$universal-stack-router`. See [Codex adapter](adapters/codex/README.md).

## Preflight check

Run `python scripts/doctor.py` (or `--json`) to verify installed stacks, `skill-index.json` manifests, and optional CLI runtimes (`pi`, `claude`, `codex`, `openspec`, `bsk`, `uv`, `gh`).

## Design

- The parent classifies the requested outcome and chooses one primary category.
- It reads only the selected specialist skill file(s).
- It dispatches a fresh child with only the task, necessary context, and selected instructions.
- Supporting stacks run only when needed; dependent work is sequenced.
- Pstack implements; planning specifies; QA verifies; security audits; UI/UX designs.

See [AGENTS.md](AGENTS.md), [Contributing](CONTRIBUTING.md), [Architecture](docs/architecture.md), [Stack catalog](docs/stack-catalog.md), [Licensing](docs/licensing.md), [Pi adapter](adapters/pi/README.md), [Claude Code adapter](adapters/claude-code/README.md), [Antigravity adapter](adapters/antigravity/README.md), and [Codex adapter](adapters/codex/README.md).

## Note on Pstack memory

By design, Universal Stack runs `pstack` in a **fresh subagent context** per task rather than loading cross-session memory automatically. This keeps focused implementation tasks fast and free of context bloat, at the trade-off of not automatically carrying `pstack`'s `recall` / `reflect` learnings across sessions. For long-running projects, keep durable repo conventions in that project's own `AGENTS.md` or `CLAUDE.md`, and invoke `recall` or `reflect` explicitly when you want cross-session mining (writing any learned skill edits to your project-local skills rather than `stacks/*/vendor/`).
