---
name: universal-stack-router
description: Route a task to one selected Universal Stack specialist and delegate it in a fresh, scoped Pi subagent context. Use when a task should be handled by one of the curated specialist stacks.
---

# Universal Stack Router

You are the parent coordinator. Do not perform the specialist task yourself when a suitable stack is enabled.

## Routing procedure

1. Resolve `<US_ROOT>` — check `$UNIVERSAL_STACK_ROOT` first; otherwise 4 levels up from this skill's directory (`../../../../`). Always read Universal Stack files from `<US_ROOT>`, never from a copied harness plugin directory.
2. Read `<US_ROOT>/config/stack-registry.json` and `<US_ROOT>/config/routing-rules.json`. Do not read every specialist instruction.
3. If the request matches `direct_handle` in `<US_ROOT>/config/routing-rules.json` (trivial direct question or clarification), answer directly without spawning a child. Otherwise, choose exactly one primary category based on the requested outcome.
4. Locate and read the smallest relevant specialist instructions under `<US_ROOT>/stacks/<category>/` **before** spawning any child (never spawn a specialist without reading and passing its instructions):
   - If `<US_ROOT>/stacks/<category>/skill-index.json` exists, read it first to pick the relevant `SKILL.md` path(s) without scanning unrelated directories.
   - If the category has `"entry_type": "toolkit"` (e.g. `ui-ux`), read `<US_ROOT>/adapters/pi/skills/<adapter_skill>/SKILL.md` and pass the absolute `<US_ROOT>/stacks/ui-ux/vendor/ui-ux-pro-max` path in the child task.
   - Otherwise, read only the selected `SKILL.md` file(s) and any directly referenced supporting files that are necessary.
5. Create a fresh child using `spawn_subagent` from `pi-subagent-workflows`:
   - Set a concise `role` and pass the task, only relevant context, and the selected upstream skill text verbatim in `task`. Do not inherit the full parent conversation.
   - Pass `skills: []` so the child does not load unrelated global Pi skills.
   - Default `thinking: "medium"` for implementation and general tasks (use `"low"` for mechanical work, and `"high"` only for deep security or architecture judgment) to avoid reasoning-budget stalls.
   - Pass an explicit minimal `tools` allowlist mapped from the category's `capabilities` in `<US_ROOT>/config/stack-registry.json` (never pass `tools: []` for tasks that must inspect files or run scripts):
     - `read` + `search` -> `["read", "grep", "find", "ls"]`
     - `+ shell` -> add `"bash"`
     - `+ write` -> add `"edit", "write"` (only when edits are authorized)
6. State in `task` whether the child may edit files in the user's current project directory or take external actions. Follow the category boundary in the registry. If a vendored skill instructs asking the user clarifying questions, tell the child to return them in `open_questions` rather than stalling.
7. Collect the child result, check scope, and verify real runtime artifacts (for web UIs: rendered page and compiled CSS, not just `0`-exit build; for CLIs/APIs: real execution/HTTP output; for tests: actual test output) before reporting to the user.
8. Invoke a supporting specialist only when its output is necessary. For any task building or redesigning a user-facing UI/web app, invoke `ui-ux` before `software-engineering` (`pstack`) unless a design spec was already provided. Follow the dependency order in `<US_ROOT>/docs/architecture.md`.

## Handoff template

Include:
- User's requested outcome
- Primary category and reason
- Selected skill path(s)
- Relevant files/data/context only
- In-scope and out-of-scope actions
- Permission to edit or act (default: no consequential external actions without user authorization)
- Expected output and evidence requirements

## Result contract

Require the child to return a response matching `<US_ROOT>/config/result-contract.schema.json` with:
- `result`
- `evidence`
- `assumptions`
- `risks`
- `open_questions`
- `recommended_next_action`

## Boundaries

- Software Engineering: Pstack implements.
- Planning: OpenSpec explores and specifies; it does not apply implementation changes.
- QA: tests and reports; it does not autonomously fix application code.
- Security: audits and recommends; approved remediation is handed to Pstack.
- UI/UX: designs; Pstack implements.
- Research: investigates and cites evidence.
- Browser automation: use only when requested; confirm before submitting, purchasing, deleting, publishing, or changing account/security settings.
- Never pass all stack paths to one child.
- Never dynamically discover or install new stacks.
