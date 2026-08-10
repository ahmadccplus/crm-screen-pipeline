# 00 — Overview & Architecture

Read this once before touching anything else. Everything downstream follows from four
decisions made here.

---

## 1. The situation

| | |
|---|---|
| **Client** | A department of a government agency |
| **System** | CRM on Microsoft Dynamics 365 / Power Platform — a **model-driven app** |
| **Design** | A **bespoke** Figma prototype, already approved, with end-to-end flows |
| **Requirements** | BRD in Word; workflow specification in Excel |
| **Design system** | Real — published components, variants, Figma Variables and Styles |
| **Access** | Local editable Figma copy. No dev seat. Figma MCP connector unreliable |
| **Constraints** | Firm-sanctioned tooling only. No third-party Figma plugins. No new data processors |
| **Runtime** | Firm AI Studio (multi-agent node graph) + local laptop |

## 2. What the output is for

The generated HTML is a **communication artifact, not shipping code**. It serves two audiences
**in sequence**, and the order gates the project.

**First — product and programme managers approve how the system works.** They walk a complete
clickable prototype, click every button, see every state, and understand each flow without
reading a BRD. This is the primary deliverable. Nothing technical proceeds until it lands.

**Then — developers build it,** from `screen-spec.json` and the annotated handoff, while the
engagement lead handles what Unified Interface cannot render natively.

A third use follows for free: generating screens that were never drawn in Figma.

It does not need to *be* the build. It needs to look production-real, be walkable by a
non-technical reviewer, and be *buildable*.

## 3. The four decisions everything rests on

### 3.1 The generator picks from a closed vocabulary

Agents compose from a fixed UI Kit built once by a human. They never author CSS, never emit a
raw hex or pixel value, never invent a component.

*Why:* "Give an LLM the BRD and ask for a nice screen" reliably produces output that looks
plausible and feels wrong — inconsistent spacing, near-miss colours, invented patterns.
Constrain the vocabulary and that failure mode disappears entirely, because the look is no
longer being generated.

### 3.2 A semantic intermediate representation

The pipeline goes spec → **`layout.json`** → HTML, never spec → HTML directly. The IR
describes *meaning* (`record-list with columns X, Y, Z and commands A, B`), never appearance
(`table with 16px padding`).

*Why:* it is reviewable and diffable; it is cheap to re-render without re-reasoning; it lets
**two renderers** skin the same tree; and it makes a Figma fallback an afternoon's work rather
than a rebuild.

### 3.3 Deterministic work stays deterministic

Word and Excel parsing, HTML templating, flow wiring, and token compliance are all handled by
scripts, not models.

*Why:* not cost — **correctness**. A model parsing a `.docx` can hallucinate a requirement. A
model templating HTML produces different output from identical input. A model checking hex
values against a token list will miss violations that a five-line regex catches perfectly.
Give the models the work that needs judgment and nothing else.

### 3.4 Design language is extracted once, never re-derived

The Figma design system is converted to tokens and a component inventory a single time, by a
human, with tooling assistance. No agent reads Figma during generation.

*Why:* it removes the least reliable dependency from the critical path, makes every run
reproducible, and means a broken Figma connector never blocks the pipeline.

## 4. The central finding: bespoke vs. model-driven

**This is the most consequential fact in the engagement.**

The approved Figma design is bespoke. A model-driven app's Unified Interface has a fixed
vocabulary and cannot render it.

| Unified Interface gives you | It does not give you |
|---|---|
| Views: columns, sort, filter, quick find, command bar | Arbitrary grid layouts |
| Forms: header → tabs → sections (1–4 columns) → fields | Free positioning or custom spacing |
| Subgrids, quick view forms, timeline | Custom components in a form slot |
| Business process flow stage bar | Bespoke navigation or page chrome |
| Dashboards: charts, lists, web resources | Meaningful restyling — org themes reach the nav bar, accent, and logo, little else |

Escape hatches exist — **custom pages** (canvas-embedded, arbitrary layout), **PCF controls**
(custom rendering in one field or dataset slot), and **HTML web resources** — and every one is
real engineering cost and long-term maintenance.

Someone discovers this gap either now, from you, with options and numbers; or in month four,
from a developer, as a change request. There is no third outcome.

### The consequence: dual rendering

```
                          ┌──► ui-kit-bespoke.css ──► the approved design
layouts/*.json ───────────┤
                          └──► ui-kit-uci.css ─────► what Dynamics will build
```

Every screen renders twice. **The delta is the buildability report** — shown, not described.
That is a far stronger artifact than a document explaining that section 4.2 isn't feasible, and
it turns an awkward finding into a professional one.

**But the two renders are not equal, and they are not simultaneous.**

Build **`ui-kit-bespoke.css` first.** It renders the review prototype that product and
programme managers approve, and approval gates everything downstream. A Figma file with partial
wiring is not something a product manager can walk — the artifact that does not exist is a
complete, clickable, every-button-works version of the approved design.

Build `ui-kit-uci.css` second, for the buildability conversation that follows approval. Its
vocabulary is small, so it is fast, and it is reusable on every Dynamics engagement afterwards.

**The comparison view is never the default.** Leading with a side-by-side puts a technical
limitation in front of people trying to evaluate whether the system does their job. Show the
approved design working end to end; surface the comparison when the conversation turns to
build.

## 5. Where things run

| | Local laptop | AI Studio |
|---|---|---|
| **Has** | The files, a filesystem, a browser, fast iteration | Sanctioned runtime, MCP connectors, team access, governance |
| **Lacks** | Team access, an audit trail | A real visual feedback loop — it cannot look at what it made |
| **Owns** | One-time setup, deterministic conversion, visual QA | The repeatable generation pipeline |

### Two things called "feedback loop"

- **Text critic loop** — generator → critic reads the HTML → *"you used `#1B4F72`, the token is
  `#1A5276`"* → regenerate. Needs only a cycle in the node graph, or a fixed multi-pass chain.
  **Achievable.**
- **Visual loop** — the agent renders, *looks* at the screenshot, compares to the Figma
  reference. Needs a headless browser in the sandbox *and* an image return path into model
  context. **Assume unavailable.** Visual QA is a human job, done locally.

## 6. Privacy posture

The line that matters is not "reading Figma" — it is **introducing a new data processor**.

| Route | Verdict |
|---|---|
| Figma's own AI agent | ✅ First-party. Figma already holds the file |
| Copy as SVG / frame export | ✅ First-party, manual, zero network |
| Figma REST API with a personal access token | ✅ First-party. Same data flow as the MCP |
| Community "Figma → HTML" plugin | ❌ Untrusted third-party code, full file read, open socket |

The plugin route is also worse on merit: plugin-generated HTML is absolutely-positioned div
soup that no developer can build from and no agent can learn a design language from.

## 7. Reading order

`01` → `02` → `03` → `04` → `05` → `06` → `07` → `08` → `09`.

Phases 02–05 can run in parallel with 03–06 if more than one person is working. Phase 06 is
the critical path: nothing downstream functions without the UI kits, and they cannot be
automated.
