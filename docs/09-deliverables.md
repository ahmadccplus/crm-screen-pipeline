# 09 — Deliverables & Handoff

What this pipeline produces, who receives it, and how to present it.

---

## The four deliverables

### 1. `specs/screen-spec.json` → **Developers**

**The primary artifact.** Model-driven screens are configured, not designed — developers need
entity and field lists, form tab/section/column structure, view column definitions, BPF stages,
and business rules. The HTML renders this; it does not replace it.

Every field and action carries `sourceRequirement`, so any developer question — *"why is this
field required?"* — resolves to a BRD section in one hop.

**Hand over with:** the BRD, so requirement IDs resolve.

---

### 2. `docs/buildability-report.md` → **Engagement lead, then client**

Where the approved bespoke design exceeds what Unified Interface can render, per screen, with a
cost estimate and the cheapest workaround.

**This is the highest-value output of the project.** It is a scope and risk finding, and its
value is almost entirely a function of *when* it lands. Delivered now, with options and
numbers, it is professional judgment. Delivered in month four by a developer, it is a change
request.

**Present it as a budget conversation, not a design critique.** Expect a mixed result —
something like 70% native constructs and 30% requiring custom pages or PCF controls. That ratio
is the finding.

Structure:

| Screen | Requested | UCI native? | Workaround | Cost |
|---|---|---|---|---|
| Case List | Custom card grid | ❌ | Custom page | HIGH |
| Case Detail | Tabbed form | ✅ | — | — |
| Approval | Inline stage editor | ⚠️ Partial | PCF control | MEDIUM |

---

### 3. `output/compare/` → **Client, for sign-off**

Side-by-side: approved design against what actually gets built.

**Walk the client through it in person.** Do not email it. Two columns and no context reads as
"we could not deliver your design"; presented properly it is "here is precisely what you get,
here is what closing each gap costs, tell us which ones matter." One is a failure report and
the other is a decision meeting, and the only difference is who is in the room.

Lead with a screen where the delta is small. Establish that most of the design survives before
showing the ones that do not.

---

### 4. `requirements/defects.md` → **BA team**

Contradictions between the Figma prototype and the workflow specification, triaged and tracked
to closure. Cheap to produce, and each unresolved item is a UAT failure avoided.

---

## Handoff checklist

- [ ] `screen-spec.json` validates against its schema
- [ ] Every field and action has a resolvable `sourceRequirement`
- [ ] Buildability report covers every screen, with costs
- [ ] Comparison pages open cleanly in a browser with no external dependencies
- [ ] Defect list is triaged, with an owner per item
- [ ] `openQuestions` from agent ① are extracted into their own list for the BA
- [ ] No client data was committed to the method repository

---

## What to say about how it was built

Worth having ready, because it will be asked.

- **Data handling.** No third-party plugins, no new data processors. Figma content was read
  through Figma's own tooling. Requirements were converted locally by deterministic scripts —
  no model was given a `.docx`.
- **Reproducibility.** Same inputs produce the same outputs. Templating and validation are
  scripts, not models.
- **Traceability.** Every generated element resolves to a BRD section.
- **Human gates.** A person reviews the specification before generation and every screen after.
  Visual QA is not automated.
- **Design fidelity.** Agents compose from a fixed vocabulary derived from the client's own
  design system. They never author styling.

---

## Reusing this on the next engagement

Portable as-is:

- `ui-kit-uci.css` — Unified Interface is the same on every Dynamics engagement. **The single
  most reusable thing here**
- All eight agent instruction files
- Every script in `tools/`
- This documentation

Rebuilt each time: `tokens.json`, `ui-kit-bespoke.css`, `component-inventory.md`.

Roughly 70% of the work carries forward. The second engagement should reach a vertical slice in
a day.
