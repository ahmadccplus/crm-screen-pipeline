# Component Inventory

> Copy to `component-inventory.md` and fill in. **This file — not the CSS — is what agent ③
> reads.** It emits component IDs; agent ④ resolves them to markup.
>
> `Use when` and `Do not use for` are the highest-leverage words in this repository. They are
> what stops the planner reaching for a plausible-but-wrong component.

---

## Entry format

```markdown
### `component-id`
**Purpose:** One sentence.
**Props:** name, name, name
**States:** default, empty, loading, error, no-permission
**UCI construct:** view | main-form | subgrid | pcf-control | ...
**Use when:** the specific situation this is correct for.
**Do not use for:** the situation it will be wrongly reached for, and what to use instead.
```

---

## Unified Interface vocabulary

The complete list. **If a screen needs something not here, that is a buildability finding, not
a CSS problem** — record it for agent ② rather than inventing a component.

### Navigation & chrome
`command-bar` · `view-selector` · `quick-find` · `pagination` · `notification-bar`

### Views
`view-grid` · `view-grid-header` · `view-grid-row` · `view-grid-cell`

### Forms
`form-header` · `form-tabs` · `form-section` · `field-row` · `field-label` · `field-control`

### Field controls
`lookup-field` · `option-set-field` · `datetime-field`

### Composite
`subgrid` · `quick-view-form` · `timeline` · `related-tab` · `bpf-stage-bar` · `dialog`

---

## Worked example

### `view-grid`
**Purpose:** Tabular list of records with selection and inline commands.
**Props:** columns[], sortable, selectable, pageSize, emptyMessage
**States:** default, empty, loading, error, no-permission
**UCI construct:** view
**Use when:** displaying more than one record of a single entity.
**Do not use for:** related records inside a form — use `subgrid`.

---

## Checklist

- [ ] Every component in both `ui-kit-uci.css` and `ui-kit-bespoke.css` has an entry
- [ ] Every entry lists all five states, **empty and error included**
- [ ] Every entry has `Use when` **and** `Do not use for`
- [ ] Every entry names its UCI construct, or is explicitly marked bespoke-only
- [ ] No component appears in one kit but not the other
