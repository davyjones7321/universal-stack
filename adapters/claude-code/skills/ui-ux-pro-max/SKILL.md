---
name: ui-ux-pro-max
description: Apply the UI/UX Pro Max design intelligence for visual product design, UX patterns, design systems, typography, color, and frontend design guidance.
---

# UI/UX Pro Max adapter (Claude Code)

The upstream UI/UX Pro Max repository is a data-and-toolkit package rather than a conventional `SKILL.md` skill. Its untouched source is imported under `<US_ROOT>/stacks/ui-ux/vendor/ui-ux-pro-max/`.

For a design task:

1. Read the user's product context and identify the target platform/framework.
2. Inspect `<US_ROOT>/stacks/ui-ux/vendor/ui-ux-pro-max/scripts/` and its `--help` output before running any script.
3. Use the upstream `data/` catalogs and templates to ground style, color, typography, component, chart, and UX recommendations.
4. Use the upstream scripts where appropriate; do not replace their logic with invented design tokens.
5. Return a compact design brief: user flows, layout, design tokens, component guidance, accessibility considerations, responsive behavior, and implementation acceptance criteria.
6. Do not edit application code. Hand approved implementation requirements to Pstack (`specialist-implementer`).

Keep this adapter separate from the imported upstream source. Never modify files under the vendor directory.
