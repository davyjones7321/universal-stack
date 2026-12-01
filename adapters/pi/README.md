# Pi adapter

## Status
Initial adapter contract; not yet runtime-tested in a local Pi installation.

## Install
From the Universal Stack checkout:

```bash
pi install git:github.com/davyjones7321/universal-stack
```

Install/import the curated vendor sources and the orchestration package:

```bash
python scripts/install_stacks.py
pi install npm:pi-subagent-workflows@0.2.0
pi install (Get-Location).Path
```

The Pi package manifest declares only the router and the UI/UX adapter skills under `adapters/pi/skills/`. Vendor skills are not globally registered: the parent reads only the selected upstream skill file and passes that text verbatim to the fresh child.

## Orchestration dependency
This adapter is designed for `pi-subagent-workflows` (0BSD, v0.2.0). It exposes `spawn_subagent` with explicit `skills` and `tools` allowlists. Each specialist call must use a fresh child context and pass only the selected stack skill(s). Do not use inherited parent context as a substitute for a scoped task brief.

The Pi package manifest records this dependency for packaged installs. When installing this checkout by local path, install the dependency separately because Pi leaves local package dependency trees untouched. Check the upstream package documentation and review its code before use.

## Runtime note
BrowserSkill's `bsk` CLI and browser extension are not installed by this adapter. See `stacks/automation` after bootstrap and the BrowserSkill upstream installation guide.
