# 06 — Build the UI Kits

**This is the critical path.** Nothing downstream works without it, and it cannot be
automated.

**Where:** local, by a human. **Time:** ~1 day for both kits.

---

## What you are building

Three artifacts:

| File | What it is |
|---|---|
| `design-system/tokens.json` | ~100–250 values in two layers: primitives and semantics |
| `design-system/component-inventory.md` | The closed vocabulary agent ③ composes from |
| `design-system/ui-kit-uci.css` + `ui-kit-bespoke.css` | Two renderers over one component ID set |

The inventory — **not** the CSS — is what agent ③ reads. It emits component IDs; agent ④
resolves them to markup. That separation keeps ③'s context small enough to reason well, and it
is what makes two renderers possible.

---

## Step 1 — `tokens.json`

Build from `01-variables-styles.json`, adding the confirmed gaps from `drift-gaps.txt`.
Validate against `design-system/tokens.schema.json`.

**Keep both layers distinct.** Flattening semantics into primitives loses the system:

```json
{
  "primitive": {
    "color": { "blue-600": "#1A5276", "grey-050": "#F4F6F7" },
    "space":  { "1": "4px", "2": "8px", "3": "12px", "4": "16px" },
    "radius": { "sm": "2px", "md": "4px" },
    "font":   { "size-100": "12px", "size-200": "14px", "size-300": "16px" }
  },
  "semantic": {
    "color-surface-raised":  "{primitive.color.grey-050}",
    "color-action-primary":  "{primitive.color.blue-600}",
    "space-field-gap":       "{primitive.space.3}",
    "font-body":             "{primitive.font.size-200}"
  }
}
```

Agents reference **semantic** names only. Primitives exist so a rebrand is a one-line change.

```bash
python tools/validate_tokens.py --schema-only
```

---

## Step 2 — `ui-kit-bespoke.css` — build this first

Build from `tokens.json` and `02-components-variants.json`. Verify by eye against
`design-system/reference/*.png`. Nothing automated replaces that comparison.

**This kit gates the project.** It renders the review prototype that product and programme
managers approve, and no technical work proceeds until they have. Fidelity here is not
cosmetic — a screen that looks approximately right invites approximate feedback.

## Step 3 — `ui-kit-uci.css`

Needed for the buildability comparison, which happens *after* approval. Its vocabulary is small
and fixed, so it is quick to build — and it is reusable on every Dynamics engagement the firm
runs afterwards, which makes it the single most portable artifact here.

**The complete Unified Interface vocabulary:**

```
command-bar          view-grid            view-grid-header     view-grid-row
view-grid-cell       view-selector        quick-find           pagination
form-header          form-tabs            form-section         field-row
field-label          field-control        subgrid              quick-view-form
timeline             bpf-stage-bar        dialog               notification-bar
lookup-field         option-set-field     datetime-field       related-tab
```

That is the whole list. **If a screen needs something not on it, that is a buildability
finding, not a CSS problem** — record it for agent ② rather than inventing a component.

Match real Unified Interface proportions, not the bespoke design: 1–4 column sections, label
above control, standard command bar height, standard grid row density. Getting this
*deliberately plain* is the point — it shows what the client will actually receive.

**Both kits implement the same component IDs.** Where the bespoke design has no equivalent for
a UCI construct — or vice versa — record it; that gap is content for the buildability report.

## Step 4 — `component-inventory.md`

Copy `design-system/component-inventory.template.md`. One entry per component:

```markdown
### `view-grid`
**Purpose:** Tabular list of records with selection and inline commands.
**Props:** columns[], sortable, selectable, pageSize, emptyMessage
**States:** default, empty, loading, error, no-permission
**UCI construct:** view
**Use when:** displaying more than one record of a single entity.
**Do not use for:** related records inside a form — use `subgrid`.
```

`Use when` / `Do not use for` are not decoration. They are what stops agent ③ reaching for a
plausible-but-wrong component, and they are the highest-leverage words in the whole repo.

---

## Step 5 — Verify the kits are complete

Render a scratch page using every component in the inventory, in every state, in both kits.
Open both in a browser side by side.

```bash
open output/compare/kit-check.html
```

**Any component that renders correctly in only one kit is a gap.** Fix it now — an incomplete
kit surfaces later as an agent emitting `{"gap": ...}` on every screen, which looks like an
agent failure and is not.

---

## Definition of done

- [ ] `tokens.json` validates against the schema, both layers present
- [ ] Every high-frequency value from `drift-gaps.txt` is either a token or consciously rejected
- [ ] Both kits implement every component ID in the inventory
- [ ] Every component documents all five states — including **empty** and **error**
- [ ] Every entry has `Use when` and `Do not use for`
- [ ] Bespoke kit verified by eye against reference PNGs
- [ ] UCI kit uses only the fixed vocabulary above

---

**Next:** [`07-ai-studio-agents.md`](07-ai-studio-agents.md)
