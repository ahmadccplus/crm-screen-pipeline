# 03 — Figma Extraction

Get the design language out of Figma using **first-party surfaces only**. No plugins, no dev
seat, no new data processor.

**Where:** Figma + local. **Time:** 1–2 hours.

---

## The privacy line

The risk boundary is **introducing a new data processor** — not reading Figma.

| Route | Verdict | Reasoning |
|---|---|---|
| Figma's built-in AI agent | ✅ **Preferred** | First-party. Figma already holds the file |
| Copy as SVG | ✅ | Manual, zero network, exact values |
| Frame export (PNG/SVG) | ✅ | Built-in export |
| REST API + personal access token | ✅ | Same data flow the MCP used |
| Community "Figma → HTML" plugin | ❌ **Never** | Untrusted code, full read access, network egress |

The plugin route is also worse on merit: the output is absolutely-positioned div soup that no
developer can build from and no agent can learn a design language from.

---

## Route A — Figma's built-in AI agent (preferred)

Ask it for four separate outputs. **Do not ask for one combined file** — a single dump runs to
six figures of lines and is unusable.

| # | Request | Saves as |
|---|---|---|
| 1 | All local variables and published styles, with resolved values | `01-variables-styles.json` |
| 2 | All published components with their variant properties | `02-components-variants.json` |
| 3 | All frame interactions and prototype transitions | `03-interactions.json` |
| 4 | Layer trees with layout and styling per screen | `04-layer-trees.json` |

File 4 is the large one. It is **reference only** and must never enter an agent's context.

### Validate before trusting — five checks

An LLM reading a canvas drifts in predictable ways.

**1. Spot-check five hex values** against a Copy-as-SVG paste (Route B). Models round and
rename colours.

**2. Confirm `lineHeight` and `letterSpacing` are present.** These are the most-omitted values
and the most visible when wrong — text at the right size with the wrong rhythm reads as fake
immediately.

**3. Check both token layers survived.** Primitives (`blue-600`) and semantics
(`color-surface-raised`) must remain distinct. Flattened to a colour list, you have kept the
paint and lost the system.

**4. Demand variants and states.** Hover, focus, disabled, error, loading, and **empty**. Empty
and error states are exactly what generated UI omits and exactly what a government CRM lives
in.

**5. Screen anatomy must be numeric.** `padding: 16px 24px; gap: 12px` is usable. "A card with
some padding" is not. If it returns prose, send it back.

---

## Route B — Copy as SVG (verification, and highest-value manual trick)

Select a frame → right-click → **Copy/Paste as → Copy as SVG** → paste into a text editor.

The markup contains **exact** `fill` values, `font-family`, `font-size`, `font-weight`,
positions, and corner radii. Do this once on your design-system page and you have the entire
token set in one paste — more precisely than any connector would give you.

- Confirm text came through as `<text>` elements, not outlined paths
- For icons use **Export → SVG** instead — it cleanly gets the whole set

Save to `design-system/figma-extract/design-system-page.svg`.

---

## Route C — Reference screenshots (required)

Select all top-level frames → Export panel → **PNG, 2x** → `design-system/reference/`.

These are your visual ground truth for phase 06 and human QA in phase 08. **The AI agent
cannot produce these and nothing substitutes for them.**

---

## Route D — REST API (optional, parallel)

The MCP connector is a wrapper around this. **A dead connector does not mean a dead API.**

1. Figma → Settings → Security → **Personal access tokens** → generate with file read scope
2. File key comes from the URL: `figma.com/design/<FILE_KEY>/…`

```bash
export TOK=<your-token>
export KEY=<file-key>

curl -H "X-Figma-Token: $TOK" "https://api.figma.com/v1/files/$KEY"           # whole document
curl -H "X-Figma-Token: $TOK" "https://api.figma.com/v1/files/$KEY/styles"    # published styles
curl -H "X-Figma-Token: $TOK" "https://api.figma.com/v1/files/$KEY/nodes?ids=1:23"
curl -H "X-Figma-Token: $TOK" "https://api.figma.com/v1/images/$KEY?ids=1:23&format=png&scale=2"
```

**Known limits.** `/v1/variables/local` is **Enterprise-plan only** — expect `403` and fall
back to Route A or B. The official Dev Mode MCP additionally requires a paid seat *and* a
locally running desktop app, which a server-side agent cannot reach regardless.

**Access gotcha.** If a firm-preconfigured connector fails on a simple file read, it is
probably authenticated to a *firm* Figma org while your editable copy sits in a personal or
different-org file. Check which account is authenticated before concluding the tool is broken.

---

## Output of this phase

```
design-system/figma-extract/
  01-variables-styles.json      → tokens.json                (phase 06)
  02-components-variants.json   → component-inventory.md     (phase 06)
  03-interactions.json          → cross-check                (phase 05)
  04-layer-trees.json           → drift analysis             (phase 04)
  design-system-page.svg        → hex verification
design-system/reference/
  *.png                          → visual QA                 (phase 08)
```

---

**Next:** [`04-drift-analysis.md`](04-drift-analysis.md)
