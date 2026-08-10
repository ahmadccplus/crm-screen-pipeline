# 08 — Vertical Slice

Prove the pipeline on three screens before generating fifty.

**Where:** AI Studio + local. **Time:** ~half a day.

---

## Why not just run everything

Under schedule pressure the instinct is to scale immediately. Resist it. A vertical slice:

- Surfaces gaps in the UI kit while they are cheap to fix
- Teaches you what the agents actually need to be told
- Produces something demoable within a day
- Turns pipeline construction into automating a path you have already walked

Building a general system before making one screen correctly is the standard way these efforts
slip.

---

## Step 1 — Choose the three screens

Pick one of each. Together they cover most of what any CRM does:

| Screen type | Exercises |
|---|---|
| **View / list** | `view-grid`, command bar, filters, empty state, pagination |
| **Main form** | Tabs, sections, field types, validation, BPF bar, subgrid |
| **Confirmation / dialog** | Modal, destructive action, error state, guard conditions |

Choose screens that exist in **both** the BRD and the Figma prototype, and that came out clean
in the phase 05 cross-check. Do not pick your hardest screen — you are testing the pipeline,
not the edge cases.

---

## Step 2 — Run it

```
① spec-compiler   → specs/screen-spec.json
   [HUMAN GATE]
② dynamics-mapper → specs/dynamics-map.json + docs/buildability-report.md
③ layout-planner  → layouts/*.json
④ html-assembler  → output/screens/{uci,bespoke}/ + output/compare/
⑤ flow-linker     → clickable prototype
⑥ validators      → defects → back to ③
⑦ annotator       → data-* attributes
```

### The human gate after ①

Do not skip it. **This is the cheapest place in the pipeline to catch an error and the most
expensive to miss one** — everything downstream inherits the spec.

Check: is every field real and traceable? Are the states complete? Did it resolve an ambiguity
it should have flagged? Does `openQuestions` reflect the genuine gaps you know exist in the
BRD?

---

## Step 3 — Local review

Review in the order the deliverables matter. **Walk the prototype first, exactly as a product
manager would** — before you look at any comparison view.

```bash
open output/prototype/index.html
```

**The prototype walk — the gating check**

- [ ] Pick a workflow, take the guided walkthrough end to end without touching anything else
- [ ] **Click every interactive element on all three screens.** Zero dead clicks
- [ ] Sample data is realistic — no `Lorem`, no `Field 1`, no empty controls
- [ ] The state switcher shows every state in business language
- [ ] The role switcher visibly changes what is available
- [ ] Walkthrough narration makes sense to someone who has not read the BRD
- [ ] No screen IDs, entity names, or requirement IDs visible anywhere
- [ ] Notes can be added and exported as quotable text

If the prototype fails any of these, stop. Nothing downstream matters until a non-technical
reviewer can walk this unaided.

**Then the renders**, against `design-system/reference/*.png`:

```bash
open output/compare/*.html
```

**Bespoke render**

- [ ] Colours match — no near-misses
- [ ] Type rhythm matches: size **and** line-height
- [ ] Spacing matches the reference
- [ ] Components are the ones a designer would have chosen
- [ ] Empty and error states exist and look deliberate

**UCI render**

- [ ] Uses only Unified Interface vocabulary
- [ ] Form structure is expressible as tabs → sections → columns → fields
- [ ] Nothing depends on custom positioning
- [ ] A Dynamics developer could build this from the render alone

**Both**

- [ ] Every field in the BRD slice appears
- [ ] Every action has a guard condition where the spec requires one
- [ ] `data-requirement` attributes resolve to real BRD sections
- [ ] Links follow the workflow spec

---

## Step 4 — Diagnose

Symptoms map to causes reliably. Fix the cause, not the output.

| Symptom | Cause | Fix |
|---|---|---|
| Dead clicks in the prototype | Transitions missing from the spec | Agent ① — then agent ⑤'s no-dead-click rule |
| Placeholder data on screen | `sampleData` absent or ignored | Agent ① `sampleData`; agent ④ populate rule |
| Reviewers confused by labels | Internal state names leaked to the UI | Agent ⑤ — business language only |
| Colours slightly off | Agent emitted literals; validator missed them | Tighten `validate_tokens.py`; re-run ⑥a |
| Layout feels generic | Inventory lacks `Use when` / `Do not use for` | Phase 06, step 4 |
| Missing states | Spec omitted them | Agent ① instructions — states list is mandatory |
| `{"gap": ...}` everywhere | Inventory is incomplete | Phase 06, step 5 |
| Renders differ structurally | IR leaked visual assumptions | Agent ③ semantic rule |
| Untraceable fields | Section numbering lost in conversion | Phase 02, step 1 — the numbering check |
| Same input, different output | A model is improvising in ④ | Force script execution |

**Every one of these is an input problem.** If you find yourself editing generated HTML by
hand, stop — you are papering over a cause that will reappear on all fifty screens.

---

## Step 5 — Decide

Only after the three screens pass:

- [ ] **The prototype walk passes every check in step 3** — this one gates the rest
- [ ] Both renders are correct and the delta is genuinely informative
- [ ] The buildability report contains findings you would defend in front of the client
- [ ] The pipeline ran without manual intervention between nodes
- [ ] Same inputs, re-run, same outputs

**If all four hold, scale.** If not, fix the cause and re-run the slice — it costs an hour.

---

## Step 6 — Scale in workflow-sized batches

Not all fifty at once. One complete workflow at a time, in dependency order, reviewing the
buildability report after each batch — findings compound, and the fifth workflow's report is
more useful if you have read the first four.

---

**Next:** [`09-deliverables.md`](09-deliverables.md)
