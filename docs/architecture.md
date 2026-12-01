# Architecture

## Layers

1. **Universal core** — taxonomy, routing rules, source lock, stack registry, and handoff/result contracts.
2. **Specialist stacks** — independent upstream material under `stacks/<category>/vendor/`. The installer imports pinned paths; it does not rewrite their contents.
3. **Harness adapters** — thin translations of the same routing contract into harness-specific invocation mechanisms.
4. **Runtime dependencies** — optional tools such as browser runtimes. These are not silently installed by the stack bootstrapper.

## Task lifecycle

1. Parent reads `config/stack-registry.json` and `config/routing-rules.json`.
2. Parent selects one primary category from the requested outcome.
3. Parent determines the smallest relevant specialist skill set inside that category.
4. Parent creates a fresh child agent with only those skill paths and the task-specific context.
5. Child executes within the handoff boundaries and returns structured findings.
6. Parent validates and synthesizes the result; additional specialists are invoked only if needed.

## Context isolation

The parent should not preload specialist files. Registry entries expose paths and boundaries, not full instructions. The child is given only the selected skill paths. The Pi adapter's intended mechanism is `pi-subagent-workflows`, whose `spawn_subagent` interface supports per-child skill/tool allowlists.

## Mixed tasks

Use dependency order rather than launching every category. Examples:
- Research → Planning → Pstack
- UI/UX → Pstack
- Security audit → approval → Pstack remediation → QA
- Pstack implementation → QA verification
- Data analysis → Documentation (if a report is requested)

## Portability

The registry and routing policy are harness-neutral. Each adapter should be a small wrapper that implements fresh child creation, selected-resource allowlisting, and result collection. Do not duplicate vendor instructions across adapters.

## Source material lifecycle

The repository tracks the coordinator, registry, source pins, and adapters. The explicit `scripts/install_stacks.py` command materializes vendor source into the local `stacks/` directory. Vendor directories are intentionally git-ignored to avoid maintaining modified forks or duplicating upstream repositories in this coordinator. Re-run the installer only when you intentionally accept a reviewed source-pin update.
