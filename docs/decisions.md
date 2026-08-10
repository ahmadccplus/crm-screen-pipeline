# Decision Log

Every significant choice, what was rejected, and why. Written so a reviewer joining in month
three does not re-litigate settled questions.

---

### D1 — Output is a communication artifact, not shipping code

**Decision.** Generated HTML serves sign-off, developer handoff, and design exploration. It is
never deployed.

**Rejected.** Producing real production front-end code. A model-driven app is *configured*, not
coded; a hand-written front end would be a parallel system nobody asked for.

**Consequence.** Optimise for fidelity, coverage, and traceability. Do not invest in build
pipelines, frameworks, or runtime performance.

---

### D2 — The generator uses a closed vocabulary and never authors CSS

**Decision.** All visual decisions live in a hand-built UI Kit. Agents reference component IDs
and token names only.

**Rejected.** Letting the model produce styled HTML directly from requirements plus reference
images.

**Why.** Unconstrained generation produces output that looks plausible and feels wrong —
near-miss colours, inconsistent spacing, invented patterns. Constraining the vocabulary removes
the failure mode at the root rather than correcting it downstream.

**Enforcement.** `tools/validate_tokens.py` fails the build on any literal colour or dimension
in generated output.

---

### D3 — A semantic intermediate representation

**Decision.** `spec → layouts/*.json → HTML`. The IR encodes meaning, never appearance.

**Rejected.** Single-hop `spec → HTML`.

**Why.** Reviewable and diffable; re-render without re-reasoning; **two renderers from one
tree**; and a Figma fallback becomes a new renderer rather than a new pipeline.

**Note.** The IR was designed before dual rendering was on the table. It is what made dual
rendering nearly free — the strongest argument for keeping an IR in any generation pipeline.

---

### D4 — Deterministic work is done by code, not models

**Decision.** Document conversion, HTML templating, flow wiring, and token compliance are
scripts.

**Rejected.** Using Opus for every node because cost is not a constraint.

**Why.** The argument is correctness, not cost. Models hallucinate requirements when parsing
documents, produce different output from identical input when templating, and miss violations a
regex catches perfectly. Reserve models for judgment.

**Split.** The critic is halved — `token-validator` (regex, exhaustive) and `spec-critic`
(Opus, semantic).

---

### D5 — Design language extracted once, by a human

**Decision.** Figma → tokens + component inventory happens a single time. No agent reads Figma
during generation.

**Rejected.** A Figma MCP call inside the generation loop.

**Why.** Automate what runs fifty times; hand-do what runs once. Removes the least reliable
dependency from the critical path — subsequently vindicated when the MCP connector went down.

---

### D6 — First-party Figma surfaces only

**Decision.** Figma's own AI agent, Copy as SVG, frame exports, and the REST API are permitted.
Third-party plugins are not.

**Why.** The risk boundary is the introduction of a new data processor, not the act of reading
Figma. A community plugin is untrusted third-party code with full file read access and network
egress. It is also worse on merit — its output is unusable div soup.

---

### D7 — Dual rendering, **bespoke first** *(revised)*

**Decision.** Every screen renders through both kits. **`ui-kit-bespoke.css` is built first**,
and the bespoke render is the default view everywhere. The comparison is a toggle.

**Context.** The approved Figma design is bespoke; the target is a model-driven app whose
Unified Interface cannot render it.

**Rejected.**
- *Bespoke only* — produces a specification developers cannot build, and a sign-off on
  something undeliverable.
- *UCI only* — politically difficult, and discards the design-exploration use case.

**Revision.** This originally specified UCI first, reasoning that the client already had the
bespoke prototype in Figma so the honest render was the artifact that did not exist.

That reasoning was wrong for the actual primary audience. A Figma file with partial wiring is
not something a product or programme manager can *walk*. The artifact that does not exist is a
complete, clickable, every-button-works version of the approved design — and per D14 that
artifact gates the entire engagement.

UCI second still holds: small vocabulary, fast to build, and the most portable thing here.

---

### D14 — Approval precedes engineering

**Decision.** The pipeline serves two audiences in a fixed order. Product and programme managers
approve a walkable prototype first; developer handoff and the buildability conversation follow.

**Consequences that ripple through the design.**

- The **review prototype** (`output/prototype/`) is the primary deliverable, not
  `screen-spec.json` — which remains primary *for developers*, second overall.
- Agent ⑤ is promoted from mechanical wiring to producing the gating artifact, at Medium
  effort rather than Low, because walkthrough narration is genuine writing for a non-technical
  reader.
- **Zero dead clicks** becomes a hard rule. One dead button and a non-technical reviewer stops
  trusting everything around it.
- **Sample data realism** becomes a hard rule, and `sampleData[]` is added to agent ①'s output.
  `Field 1 / Lorem ipsum` reads as "this is not real" and costs more credibility than any
  layout flaw.
- Role and state switching become first-class review controls in business language. *"What does
  an approver see that a requester doesn't?"* is frequently a product manager's first question.
- The buildability report is **sequenced after approval**. Leading with constraints in front of
  people evaluating whether the system does their job is the wrong conversation at the wrong
  time.

**Why.** Requirements risk resolves in the approval session, not the handoff. Building the
technical artifacts against a flow nobody has signed off is how the expensive rework happens.

---

### D8 — The buildability report is a primary deliverable

**Decision.** `docs/buildability-report.md` is promoted from byproduct to deliverable, with per-
item cost estimates.

**Why.** On a model-driven engagement, the gap between an approved bespoke design and Unified
Interface's ceiling is a scope and risk finding. Surfaced early with numbers it is professional
judgment; surfaced in build it is a change request.

---

### D9 — `screen-spec.json` is the primary *developer* artifact

**Decision.** The spec, not the HTML, is what developers build from. Per D14 it is second
overall — the review prototype gates it.

**Why.** Model-driven screens are configured, not designed. Developers need entity and field
lists, form tab/section/column structure, view column definitions, BPF stages, and business
rules. The HTML renders that; it does not replace it.

---

### D10 — Repository holds no client data

**Decision.** This repo contains method, tooling, and agent instructions. `.gitignore` excludes
every client artifact path by default.

**Why.** A method repository on general-purpose hosting is fine. Client BRD content and design
extracts are not. Keeping the boundary structural rather than procedural means it holds under
time pressure.

**Note.** The "repo as bridge" pattern — agents reading inputs via the GitHub MCP — refers to a
**separate repository on firm-controlled GitHub Enterprise**, not this one.

---

### D11 — Frequency analysis targets drift, not reduction

**Decision.** Run the frequency pass over the layer-tree dump and diff it against the variables
file.

**Context.** Originally intended to reduce a 180k-line dump to a usable token set. Once the
extract was split, the variables file already *was* the curated token set.

**Why.** The valuable question became: which high-frequency values appear in real screens but
not in the token system? Those are genuine patterns the design system never captured, and the
generator will need them. Same script, better question.

---

### D12 — Assume no visual feedback loop

**Decision.** Visual QA is a human task performed locally. Agents get a text critic only.

**Why.** A visual loop needs a headless browser in the execution sandbox *and* an image return
path into model context. Most sandboxes have neither. Designing around its absence costs
nothing; depending on its presence risks the schedule.

---

### D13 — Vertical slice before scale

**Decision.** Prove the pipeline on three screens — one view, one main form, one confirmation —
before generating fifty.

**Why.** Those three cover most of what any CRM does. The UI Kit falls out as a byproduct, and
you learn what the agents actually need to be told. Building a general system before making one
screen correctly is the standard way these efforts slip.
