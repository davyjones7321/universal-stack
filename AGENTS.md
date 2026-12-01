# Universal Stack — Agent Operating Contract

## Mission
Route a user's task to the smallest appropriate specialist stack, execute it in a fresh child-agent context, and return a consolidated result. This repository is a coordinator plus a curated set of independent upstream stacks.

## Non-negotiable rules
1. Do not dynamically search for, discover, or install new skills. Only use stacks explicitly enabled in `config/stack-registry.json`.
2. Do not rewrite, merge, summarize-over, or silently patch upstream specialist instructions. Keep each imported source in its own vendor directory and preserve its license and attribution.
3. Classify by requested outcome, not by keywords. Select exactly one primary category.
4. Do not load every stack into the parent context. The parent reads the registry and only the minimal routing metadata.
5. Dispatch a fresh child agent for specialist execution. Give it only: the task, relevant user-provided context/evidence, selected stack skill paths, boundaries, and expected output.
6. Do not pass unrelated conversation history, unrelated stack instructions, credentials, or private data to a child.
7. Supporting specialists are opt-in per task, not automatic. For mixed tasks, order dependent work and parallelize only independent work.
8. The parent owns user communication, approval gates, and synthesis. A child must not expand scope or take consequential actions not authorized by the user.
9. Keep the universal routing core separate from harness-specific adapters.
10. Pstack owns implementation. Planning specifies; QA tests and reports; Security audits; UI/UX designs. Pstack implements approved changes.

## Standard handoff
Every child task must state:
- Objective and primary category
- Allowed stack skill path(s)
- Relevant context and evidence only
- Explicit in-scope and out-of-scope work
- Whether edits or external actions are permitted
- Required deliverable and evidence standard

## Result contract
Children return: `result`, `evidence`, `assumptions`, `risks`, `open_questions`, and `recommended_next_action`. The parent checks the result against the task and reports any limitations.

## Adding a stack
A human explicitly selects it. Add its category/entry in `config/stack-registry.json`, pin the upstream commit and selected sparse paths in `config/sources.lock.json`, document the license in `docs/licensing.md`, and add routing guidance. Do not create runtime discovery or auto-install behavior.
