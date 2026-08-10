# 07 — AI Studio Agents

Seven nodes. Full instruction bodies live in [`../agents/`](../agents/) — paste each file into
its agent's Instructions field verbatim.

**Where:** firm AI Studio. **Time:** ~2 hours to configure all seven.

---

## Configuration table

| Order | Agent | Model | Effort | Capabilities | Tools |
|---|---|---|---|---|---|
| 1 | [`spec-compiler`](../agents/01-spec-compiler.md) | Opus 4.6 | High | Generation, Code execution | GitHub |
| 2 | [`dynamics-mapper`](../agents/02-dynamics-mapper.md) | Opus 4.6 | High | Generation, Web search | GitHub, Open web search |
| 3 | [`layout-planner`](../agents/03-layout-planner.md) | Opus 4.6 | High | Generation | GitHub |
| 4 | [`html-assembler`](../agents/04-html-assembler.md) | Opus 4.6 | Low | Code execution | GitHub |
| 5 | [`flow-linker`](../agents/05-flow-linker.md) ⭐ | Opus 4.6 | Medium | Code execution, Generation | GitHub |
| 6a | [`token-validator`](../agents/06a-token-validator.md) | Opus 4.6 | Low | Code execution | GitHub |
| 6b | [`spec-critic`](../agents/06b-spec-critic.md) | Opus 4.6 | High | Generation | GitHub |
| 7 | [`annotator`](../agents/07-annotator.md) | Opus 4.6 | Medium | Generation | GitHub |

**Build ① and ② first, then stop and evaluate.** Both produce standalone value — a traceable
specification and a buildability report — and if the node graph turns out not to support the
⑥→③ cycle you will have learned that before it costs anything.

⭐ **Agent ⑤ produces the gating deliverable** — the review prototype that product and programme
managers approve before any technical work proceeds. It runs at Medium rather than Low because
its walkthrough narration is genuine writing for a non-technical reader.

### On "Opus everywhere"

Fine for every node that reasons. Nodes ④ and ⑥a are configured with **Low** effort and **Code
execution** because their work is mechanical. The argument is not cost, it is correctness: a
model improvising HTML produces different output from identical input, which reintroduces
exactly the nondeterminism the intermediate representation exists to remove.

Their instructions direct them to *run a script*, not to author output.

---

## Graph wiring

```
①  spec-compiler
      │
   [HUMAN GATE — review specs/screen-spec.json]
      │
      ▼
②  dynamics-mapper
      │
      ▼
③  layout-planner ◄─────────────┐
      │                          │
      ▼                          │
④  html-assembler                │ defects
      │                          │
      ▼                          │
⑤  flow-linker                   │
      │                          │
      ▼                          │
⑥a token-validator ──┐           │
⑥b spec-critic ──────┴───────────┘
      │
      │ (clean)
      ▼
⑦  annotator
      │
   [HUMAN GATE — visual QA, local browser]
```

**If the node graph will not do the ⑥→③ cycle,** run ③→④→⑤→⑥ as a fixed three-pass chain
instead. Do not spend time fighting the tool — three passes catches nearly everything a cycle
would.

---

## Getting files to the agents

Two routes; both work.

**GitHub MCP (preferred for anything that changes).** Agent instructions, the UI kits, and the
component inventory live in a repository on **firm-controlled GitHub Enterprise** — not the
public method repo. Agents read and write through the connector, which gives you version
history and an audit trail for free.

**File upload (fine for stable inputs).** `brd.md`, `workflows.json`, `tokens.json`. Less
friction, no versioning.

> **Never upload `04-layer-trees.json`.** It is reference material for local scripts and will
> exhaust any agent's context.

### Context budget

Agent ③ is the tightest. Give it:

- ✅ `component-inventory.md` — names, props, when-to-use
- ✅ `tokens.json` — semantic layer
- ✅ `screen-spec.json` — the current slice only
- ✅ `dynamics-map.json`
- ❌ **Not** `ui-kit-*.css` — agent ④ resolves IDs to markup
- ❌ **Not** layer trees, the BRD, or the full workflow spec

If ③ starts producing vague trees, it is almost always context bloat. Cut inputs before
touching the prompt.

---

## Two amendments to earlier drafts

If you configured agents from an earlier version of these instructions, apply both.

**Agent ③ — add to HARD RULES:**

```
- The tree is SEMANTIC, not visual. Emit "record-list with columns X, Y, Z and
  commands A, B" — never "table with 16px padding". Two renderers consume this
  tree and skin it differently. Any visual assumption breaks one of them.
```

**Agent ④ — replace the output line:**

```
Render each layout TWICE: once through ui-kit-uci.css to output/screens/uci/,
once through ui-kit-bespoke.css to output/screens/bespoke/. Emit
output/compare/<screen-id>.html placing the two side by side.
```

---

## Testing each agent in isolation

Before wiring the graph, run each against one screen:

| Agent | Pass condition |
|---|---|
| ① | Valid JSON; every field has `sourceRequirement`; ambiguities in `openQuestions`, not resolved |
| ② | Every screen assigned a construct; non-native elements flagged with a cost estimate |
| ③ | Only inventory component IDs; zero literal values; a tree per state including empty |
| ④ | Identical input produces byte-identical output across two runs |
| ⑤ | Every `transitions[]` entry becomes a working link |
| ⑥a | Introduce a stray `#FF0000` — it must be caught |
| ⑥b | Delete a required field from a screen — it must be caught |
| ⑦ | Every element carries a `data-requirement` attribute |

The ⑥a and ⑥b tests are the ones worth actually performing. A validator nobody has seen fail is
a validator nobody knows works.

---

**Next:** [`08-vertical-slice.md`](08-vertical-slice.md)
