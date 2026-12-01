# Contributing to Universal Stack

Contributions are welcome—especially harness adapters, config/installer tests, documentation improvements, and curated specialist stacks.

## Core Principles

1. **Do not patch upstream vendor files.** Each stack lives in `stacks/<category>/vendor/` and is imported untouched via `scripts/install_stacks.py`.
2. **No runtime discovery or auto-install.** All stacks must be explicitly curated and pinned to a 40-character commit SHA in `config/sources.lock.json`.
3. **Preserve upstream licenses.** Every stack must declare its license in `config/sources.lock.json` (`license_path`) and `docs/licensing.md`.
4. **Keep core and adapters separate.** Harness-specific instructions belong under `adapters/<harness>/`, never inside `config/` or `stacks/`.
5. **No personal or machine-specific paths.** Use placeholder paths in docs and examples.

## Development Setup & Checks

Requirements: Git and Python 3.10+.

```bash
python -m pip install pytest
pytest -v
```

If you have bootstrapped `stacks/` (`python scripts/install_stacks.py`), you can also verify your local environment with:

```bash
python scripts/doctor.py
```

## Adding a Specialist Stack

1. Pin the upstream repository URL, 40-character commit SHA, `license_path`, `sparse_paths`, and destination in `config/sources.lock.json`.
2. Add or update the category in `config/stack-registry.json` with `skill_roots`, `capabilities`, and `boundary`.
3. Add or update the routing rule in `config/routing-rules.json`.
4. Document the upstream license in `docs/licensing.md` and the stack scope in `docs/stack-catalog.md`.
5. Run `python scripts/install_stacks.py --stack <category>` and `pytest -v`.

## Adding or Updating a Harness Adapter

1. Add a thin adapter under `adapters/<harness>/` that reads `config/stack-registry.json`, `config/routing-rules.json`, and `stacks/<category>/skill-index.json`.
2. Enforce capability boundaries natively for that harness (`read`/`search` vs `shell` vs `write`).
3. Update `config/harnesses.json`, `README.md`, and `tests/test_config.py`.
4. Run `pytest -v` before opening a PR.
