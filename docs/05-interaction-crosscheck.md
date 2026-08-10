# 05 — Interaction Cross-Check

Compare the Figma prototype's wiring against the Excel workflow specification. Every
disagreement is a requirements defect.

**Where:** local. **Time:** ~30 minutes.

---

## Why do this before generating anything

You have two independent statements of how the system flows: what the designer wired in Figma,
and what the BA wrote in Excel. They were produced by different people at different times and
**they will not fully agree**.

Generating screens from a specification that contradicts the approved prototype produces
screens that are wrong in ways nobody notices until UAT. This is the cheapest defect-finding on
the project — one script, thirty minutes, run before a single screen exists.

---

## Step 1 — Map your column names

The script cannot guess your Excel headers. Inspect them:

```bash
python -c "
import json; d=json.load(open('requirements/workflows.json'))
for s, rows in d.items():
    if rows: print(s, '->', list(rows[0].keys()))
"
```

Then edit the two marked lines in `tools/check_interactions.py`:

```python
# ADAPT — match your Figma export's field names
figma_edges = {(i["sourceName"], i["destinationName"]) for i in figma}

# ADAPT — match your Excel column headers
spec_edges = {(r["Screen"], r["Next Screen"])
              for rows in flows.values() for r in rows
              if r.get("Screen") and r.get("Next Screen")}
```

Common Figma field names: `sourceName` / `destinationName`, `from` / `to`,
`sourceNodeName` / `destinationNodeName`.

---

## Step 2 — Run it

```bash
python tools/check_interactions.py > requirements/defects.md
cat requirements/defects.md
```

```
## In Figma, not in spec  (3)
  Case Detail -> Reassign Dialog
  Case List -> Bulk Export
  Approval -> Rejection Reason

## In spec, not in Figma  (2)
  Case Intake -> Duplicate Check
  Approval -> Escalation
```

---

## Step 3 — Triage every line

Nothing here is noise. Each row is one of four things:

| Category | Meaning | Owner |
|---|---|---|
| **Design ahead of spec** | Designer solved something the BA hasn't written up | BA — update the spec |
| **Spec ahead of design** | Requirement exists, was never designed | Designer — or accept a UCI default |
| **Naming mismatch** | Same screen, different label in each artifact | You — normalise, then re-run |
| **Genuine contradiction** | The two disagree on behaviour | **Escalate.** Someone must decide |

Normalise naming mismatches first — they inflate the list and hide the real findings. Re-run
after each normalisation pass.

---

## Step 4 — Resolve before proceeding

Do not run agent ① against a specification with unresolved contradictions. It will faithfully
encode the contradiction into `screen-spec.json`, and agent ① is instructed to record both
readings in `openQuestions` rather than pick a winner — which is correct, but means the
ambiguity propagates to every downstream artifact.

Track each item to closure in `requirements/defects.md`.

---

## What good looks like

A handful of naming mismatches and two or three real findings is **normal and healthy** — it
means both artifacts have substance. Zero differences usually means one artifact was generated
from the other and is not an independent check. Dozens of differences means the two have
diverged badly and need reconciliation before any generation is worthwhile.

---

## Output of this phase

| File | Purpose |
|---|---|
| `requirements/defects.md` | Triaged defect list, one of the four project deliverables |

---

**Next:** [`06-ui-kits.md`](06-ui-kits.md)
