---
name: ui-craft
description: Design and review visible UI with explicit hierarchy, shared tokens, restraint and visual QA. Use before implementing or reviewing screens, navigation, forms, charts or data-dense dashboards, especially when a layout feels busy, flat, inconsistent or almost right.
---

# UI craft

Use this skill for any visible change. The goal is not a fashionable look. The goal is a calm, precise interface where hierarchy, spacing and colour carry meaning.

## When to use

Use it when you are about to add or change a screen, panel, navigation, form, chart, financial row, modal or responsive layout. Also use it when an existing UI feels "almost right", inconsistent, too busy, too flat, or like it is accumulating one-off fixes.

Do not use it for purely structural refactors that cannot change what the user sees. For those, keep the behaviour identical and leave the visual review to a visible change.

## Workflow

### 1. State the hierarchy

Write one sentence:

> On this screen, the user must first see **X**, then compare **Y**, and the next action is **Z**.

Name:

- one dominant element;
- at most two secondary groups;
- one primary action;
- what can be deferred to a detail surface.

If you cannot name the dominant element, do not start styling.

### 2. Inventory the existing system

Before adding CSS or components, list the tokens and patterns already available:

- spacing values and layout gaps;
- type roles and weights;
- surface, border, text and status colours;
- radii and elevation;
- row, panel, disclosure, notice, amount and detail components.

Reuse them. A new token is allowed only when an existing role genuinely cannot express the need. Add it once, name it semantically and use it everywhere.

Before choosing tokens or status colours, read the project's UI guide, product rules and token definitions. Project-specific financial or domain rules always take precedence over this generic workflow.

### 3. Compose in reading order

- Put the dominant number or list first.
- Group related facts by proximity; use surfaces before borders.
- Keep one primary action; demote the rest.
- Let secondary text recede through colour and weight, not through tiny font sizes.
- Use full-width rows for comparisons; use panels for genuinely bounded objects.
- Prefer a bounded internal scroll or a detail disclosure over growing the whole tab.
- Keep the same object looking like the same object on desktop and mobile.

### 4. Apply the visual rules

- **Type:** one page title, one panel title, one body role, one label role, one caption role. Two weights are enough.
- **Numbers:** tabular numerals, consistent precision, primary amount visibly stronger than supporting amounts.
- **Colour:** neutral surfaces; amber for attention; red only for critical or negative consequences. Do not use red as decoration.
- **Borders:** use fewer. A border must separate something meaningful. Prefer spacing, surface contrast or a single divider.
- **Radii:** use the shared control/panel/pill values only.
- **Spacing:** use the spacing scale. Avoid arbitrary 13/17/19px gaps.
- **Chrome:** navigation, period and utilities must read as one header, not as competing toolbars.
- **Density:** preserve at-a-glance reading. Remove non-data ink before shrinking text.
- **Actions:** make the primary action unambiguous. Secondary and tertiary actions should not look equally important.

### 5. Check every state

- loading, empty, error, stale and partial data;
- long labels and amounts with cents;
- positive, negative, zero and unknown values;
- private mode or any masking mode;
- keyboard focus and focus return;
- the relevant desktop and mobile widths;
- flag-off and alternate layouts when a flag exists.

### 6. Run visual QA

Use the **squint test**: blur or squint at the screenshot. The intended dominant element should still win. Then answer:

1. What are the first three things I see?
2. Is any decorative element louder than the primary message?
3. Are any two regions the same visual weight when one is clearly more important?
4. Does the eye move in the intended order?
5. Is there any border, pill or colour that exists only because it was easy to add?

Also check contrast, alignment, tabular figures, focus visibility and horizontal overflow.

### 7. Report evidence

Include:

- before/after screenshots at the relevant widths;
- the hierarchy sentence;
- the tokens and patterns reused;
- any new token and why it was necessary;
- checks run;
- visual debt deliberately left behind.

## Anti-patterns

Reject these unless there is a specific reason:

- every panel using the same border, radius, white surface and heading size;
- red backgrounds or bars for ordinary warnings;
- a new font size, radius, hex colour or gap for one screen;
- segmented-control navigation competing with a toolbar;
- oversized numbers without a clear role;
- grey text on coloured backgrounds without checking contrast;
- tiny labels used to create hierarchy instead of spacing and weight;
- full-page scroll when one bounded panel or detail view would do;
- adding decoration before the hierarchy is settled.

## References

Read only what the current task needs:

- `references/sources.md` — primary engineering and design sources behind this skill. Read it when a visual decision needs a principle or citation.

## Output

Return:

1. The hierarchy sentence.
2. The visual decision and the tokens/patterns used.
3. Any new token, with justification.
4. The checks and captures run.
5. Remaining visual debt.

## Definition of done

- The hierarchy sentence is true in the rendered screenshot.
- No unexplained token values were introduced.
- Red is reserved for critical meaning.
- The primary action is unambiguous.
- Keyboard, privacy and financial meaning still work.
- The relevant viewport and mobile checks pass.
- The before/after evidence makes the visual decision reviewable.
