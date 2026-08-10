# 09 — Deliverables & Handoff

What this pipeline produces, in the order it matters.

---

## Sequencing: approval before engineering

The pipeline serves two audiences in sequence, and the order is not negotiable.

**First — product and programme managers approve how the system works.** They need to walk it,
click every button, see each state, and understand the flow without reading a BRD. Nothing
technical proceeds until this lands.

**Then — developers build it, and the engagement lead handles what cannot be built natively.**

Both audiences are served by the same pipeline, but the first gates the second.

---

## 1. `output/prototype/` → **Product & programme managers** ⭐

**The primary deliverable.** A complete, walkable version of the approved design where every
button does something.

| Element | Why it matters to this audience |
|---|---|
| Persistent shell and navigation | Reads as a system, not a deck of screens |
| Guided walkthrough per workflow | You can walk a room through it — narration is written for someone who has never seen the BRD |
| State switcher in plain language | They see "No results" and "Something went wrong" without having to trigger them |
| Role switcher | *"What does an approver see that a requester doesn't?"* — often their single biggest question |
| Numbered note pins | Feedback that can be quoted precisely instead of "the screen with the table" |
| Zero dead clicks | One dead button and they stop trusting everything else |
| Bespoke render by default | They evaluate the approved design, not a technical limitation |

**Present it, don't send it.** Open with the guided walkthrough of the most familiar workflow.
Let them drive afterwards. Collect notes in the session — they are far better in the room than
by email a week later.

### Sample data is load-bearing here

Realistic case references, names, dates, and statuses. `Field 1 / Lorem ipsum / Test Test`
destroys credibility with a non-technical audience faster than any layout flaw, because it
signals the thing is a mock rather than a preview. Agent ① extracts `sampleData` from the BRD;
where the BRD gives none, plausible domain-appropriate values are required, not optional.

---

## 2. `specs/screen-spec.json` → **Developers**

**The primary technical artifact**, delivered after approval. Model-driven screens are
configured, not designed — developers need entity and field lists, form tab/section/column
structure, view column definitions, BPF stages, and business rules. The prototype shows intent;
this specifies it.

Every field and action carries `sourceRequirement`, so *"why is this field required?"* resolves
to a BRD section in one hop.

**Hand over with:** the BRD, so requirement IDs resolve, and `output/handoff/` from agent ⑦.

---

## 3. `docs/buildability-report.md` → **Engagement lead, then client**

Where the approved bespoke design exceeds what Unified Interface can render, per screen, with a
cost estimate and the cheapest workaround.

Its value is almost entirely a function of *when* it lands. Delivered early with options and
numbers it is professional judgment; delivered in month four by a developer it is a change
request.

**Sequence it after approval, not before.** Leading with constraints in front of people trying
to evaluate whether the system does their job is the wrong conversation at the wrong time. Once
they have approved the flow, "here is what each gap costs to close, tell us which matter"
becomes a budget decision they are equipped to make.

`output/compare/` — the side-by-side render — supports this conversation. Lead with a screen
where the delta is small; establish that most of the design survives before showing the ones
that do not.

---

## 4. `requirements/defects.md` → **BA team**

Contradictions between the Figma prototype and the workflow specification, triaged and tracked
to closure. Cheap to produce, and each unresolved item is a UAT failure avoided.

---

## Handoff checklist

**Before the approval session**

- [ ] Every interactive element on every screen does something — click them all
- [ ] Sample data is realistic throughout, no placeholders anywhere
- [ ] Walkthrough narration comprehensible without the BRD
- [ ] State and role switchers work on every screen that defines them
- [ ] Opens from a filesystem with no network; survives zip and email
- [ ] No screen IDs, entity names, or requirement IDs visible by default

**Before the technical handoff**

- [ ] Approval obtained and notes incorporated
- [ ] `screen-spec.json` validates against its schema
- [ ] Every field and action has a resolvable `sourceRequirement`
- [ ] Buildability report covers every screen, with costs
- [ ] `openQuestions` extracted into their own list for the BA
- [ ] Defect list triaged with an owner per item
- [ ] No client data committed to the method repository

---

## What to say about how it was built

Worth having ready, because it will be asked.

- **Data handling.** No third-party plugins, no new data processors. Figma content was read
  through Figma's own tooling. Requirements were converted locally by deterministic scripts — no
  model was given a `.docx`.
- **Reproducibility.** Same inputs, same outputs. Templating and validation are scripts.
- **Traceability.** Every generated element resolves to a BRD section.
- **Human gates.** A person reviews the specification before generation and every screen after.
  Visual QA is not automated.
- **Design fidelity.** Agents compose from a fixed vocabulary derived from the client's own
  design system. They never author styling.

---

## Reusing this on the next engagement

Portable as-is: the prototype shell and review toolbar, `ui-kit-uci.css` (Unified Interface is
identical everywhere), all eight agent instruction files, every script, this documentation.

Rebuilt each time: `tokens.json`, `ui-kit-bespoke.css`, `component-inventory.md`.

Roughly 70% carries forward. The second engagement should reach a vertical slice in a day.
