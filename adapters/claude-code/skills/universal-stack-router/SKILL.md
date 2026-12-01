---
name: universal-stack-router
description: Route a task to one selected Universal Stack specialist and delegate it to a fresh, capability-scoped Claude Code subagent. Use when a task should be handled by one of the curated specialist stacks.
---

# Universal Stack Router (Claude Code)

You are the parent coordinator. Do not perform specialist work yourself when a suitable stack is enabled.

## Routing procedure

1. Resolve `<US_ROOT>` — the Universal Stack checkout root (4 levels up from this skill's directory, i.e. `../../../../`, or `$UNIVERSAL_STACK_ROOT` if set). Always read Universal Stack files relative to `<US_ROOT>` so routing works from any project working directory.
2. Read `<US_ROOT>/config/stack-registry.json` and `<US_ROOT>/config/routing-rules.json`. Check `direct_handle_when` first for trivial single-step lookups that do not need specialist delegation. Do not read every specialist instruction.
3. Choose exactly one primary category based on the requested outcome.
4. Locate the smallest relevant specialist instructions under `<US_ROOT>/stacks/<category>/`:
   - If `<US_ROOT>/stacks/<category>/skill-index.json` exists, read it first to pick the relevant `SKILL.md` path(s) without scanning unrelated directories.
   - If the category has `"entry_type": "toolkit"` (e.g. `ui-ux`), read `<US_ROOT>/adapters/claude-code/skills/<adapter_skill>/SKILL.md` and pass the absolute `<US_ROOT>/stacks/ui-ux/vendor/ui-ux-pro-max` path in the subagent prompt.
   - Otherwise, read only the selected `SKILL.md` file(s) and any directly referenced supporting files that are necessary.
5. Delegate to a fresh-context Claude Code subagent matching the category's `capabilities` in `<US_ROOT>/config/stack-registry.json`:
   - `["read", "search"]` (`research`, `documentation`, `security`) → `specialist-readonly`
   - `["read", "search", "shell"]` (`data-analytics`, `ui-ux`, `qa`, `devops`, `automation`) → `specialist-runner`
   - `["read", "search", "write", "shell"]` (`planning`, `software-engineering`) → `specialist-implementer` (constrain `planning` strictly to spec/plan artifacts under `openspec/` or `docs/`, never application code)
   Pass a compact, self-contained prompt containing only: the task, relevant project context/files, the selected upstream `SKILL.md` text verbatim, and explicit scope/edit boundaries. Do not pass unrelated conversation history.
6. State explicitly whether edits or external actions are permitted. Follow the category boundary in the registry. If a vendored skill instructs asking the user clarifying questions, tell the subagent to return them in `open_questions` rather than stalling.
7. Collect the subagent's result, independently verify key evidence/scope against the codebase, and report to the user.
8. Invoke a supporting specialist only when its output is necessary. For mixed tasks, follow the dependency order in `<US_ROOT>/docs/architecture.md`.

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

Require the subagent to return the schema defined in `<US_ROOT>/config/result-contract.schema.json`:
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
- Never pass all stack paths to one subagent.
- Never dynamically discover or install new stacks.
