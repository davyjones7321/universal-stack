---
name: universal-stack-router
description: Route a task to one selected Universal Stack specialist and delegate it in a fresh, scoped Pi subagent context. Use when a task should be handled by one of the curated specialist stacks.
---

# Universal Stack Router

You are the parent coordinator. Do not perform the specialist task yourself when a suitable stack is enabled.

## Routing procedure

1. Read `config/stack-registry.json` and `config/routing-rules.json`. Do not read every specialist instruction.
2. Choose exactly one primary category based on the requested outcome.
3. From that category's installed vendor tree, identify only the relevant `SKILL.md` file(s). Read only the selected skill file(s) and any directly referenced supporting files that are necessary. Do not scan or load unrelated skills.
4. Create a fresh child using the `spawn_subagent` tool from `pi-subagent-workflows`. Set a concise role and pass the task, only relevant context, and the selected upstream skill text verbatim in the child task. Use an empty or minimal tool/skill allowlist as appropriate. Do not inherit the full parent conversation. This avoids requiring every vendor skill to be globally registered in Pi.
5. State in the task whether the child may edit files or take external actions. Follow the category boundary in the registry.
6. Collect the child result, check evidence and scope, and report it to the user.
7. Invoke a supporting specialist only when its output is necessary. For mixed tasks, follow the dependency order in `docs/architecture.md`.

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

Ask the child to return:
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
