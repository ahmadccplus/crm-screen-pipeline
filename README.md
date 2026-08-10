# CRM Screen Generation Pipeline

An agent pipeline that turns a **BRD** (Word) and a **workflow specification** (Excel) into
production-fidelity HTML screens, inheriting the design language of an existing Figma
prototype — and reporting honestly on what a Dynamics 365 **model-driven app** can actually
build.

> **This repository contains method, tooling, and agent instructions only.**
> No client data. See [`.gitignore`](.gitignore) — every client artifact path is excluded
> by default. Read [`docs/10-data-handling.md`](docs/10-data-handling.md) before adding files.

---

## The problem in one paragraph

A government agency department is getting a CRM built on Dynamics 365. There is an approved,
**bespoke** Figma prototype, a BRD in Word, and a workflow spec in Excel. The target is a
**model-driven app**, whose Unified Interface cannot render a bespoke design. Screens must be
produced quickly, consistently, and in a form developers can build from — using only
firm-sanctioned tooling, with no third-party Figma plugins and no new data processors.

## What this produces

Two audiences **in sequence** — approval gates engineering.

| Deliverable | What it is | Who it's for |
|---|---|---|
| `output/prototype/` | Walkable prototype: persistent shell, guided walkthrough, state and role switching, zero dead clicks | **Product & programme managers — the primary artifact** |
| `specs/screen-spec.json` | Structured, requirement-traceable screen definitions | Developers — primary technical artifact |
| `docs/buildability-report.md` | Where the bespoke design exceeds Unified Interface, costed | Engagement lead, client — *after* approval |
| `requirements/defects.md` | Contradictions between the Figma prototype and the workflow spec | BA team |

## The core principle

> **The generator picks from a closed vocabulary. It never authors CSS.**

Every visual decision is made once, by a human, in `design-system/`. Agents compose and
populate; they do not style. The reason output looks production-real is that the look isn't
generated at all. If a screen needs something the kit lacks, the kit is extended
deliberately — the agent never improvises.

## Pipeline

```
requirements/brd.md + requirements/workflows.json
        │
        ▼
  ① spec-compiler ──────────► specs/screen-spec.json          [HUMAN GATE]
        │
        ▼
  ② dynamics-mapper ────────► specs/dynamics-map.json
        │                     docs/buildability-report.md
        ▼
  ③ layout-planner ─────────► layouts/*.json  (semantic IR)   ◄── component-inventory.md
        │
        ▼
  ④ html-assembler ─────────► output/screens/bespoke/ ◄── ui-kit-bespoke.css  (primary)
        │                     output/screens/uci/     ◄── ui-kit-uci.css
        │                     output/compare/          (toggle, never the default)
        ▼
  ⑤ flow-linker ────────────► output/prototype/  ⭐ THE GATING DELIVERABLE
        │                     shell · walkthrough · state + role switching
        │
        ▼
  ⑥a token-validator  ──┐
  ⑥b spec-critic ───────┴───► defects ──► back to ③
        │
        ▼
  ⑦ annotator ──────────────► req-ID + Dynamics field mapping
        │
        ▼
                              [HUMAN GATE — visual QA, local]
```

`layouts/*.json` is the pivot of the whole design. It is **semantic, not visual** — which is
what lets two renderers skin the same tree, and what makes a Figma fallback an afternoon
rather than a restart.

## Documentation

Read in order.

| # | Document | |
|---|---|---|
| 00 | [Overview & architecture](docs/00-overview.md) | The whole design in one read |
| 01 | [Environment setup](docs/01-environment-setup.md) | Prerequisites, folders, deps |
| 02 | [Convert requirements](docs/02-convert-requirements.md) | Word → Markdown, Excel → JSON |
| 03 | [Figma extraction](docs/03-figma-extraction.md) | First-party routes, no plugins |
| 04 | [Drift analysis](docs/04-drift-analysis.md) | Separating the system from the noise |
| 05 | [Interaction cross-check](docs/05-interaction-crosscheck.md) | Free requirements defects |
| 06 | [Build the UI kits](docs/06-ui-kits.md) | The closed vocabulary, both renderers |
| 07 | [AI Studio agents](docs/07-ai-studio-agents.md) | All seven, paste-ready |
| 08 | [Vertical slice](docs/08-vertical-slice.md) | Prove it on three screens |
| 09 | [Deliverables & handoff](docs/09-deliverables.md) | What goes to whom |
| 10 | [Data handling](docs/10-data-handling.md) | Privacy rules for this repo |
| — | [Decision log](docs/decisions.md) | Every choice and why |

## Layout

| Path | Contents | Committed? |
|---|---|---|
| `docs/` | Method documentation | ✅ |
| `agents/` | Agent instructions — paste into AI Studio | ✅ |
| `tools/` | Deterministic converters and validators | ✅ |
| `design-system/*.schema.json`, `*.template.md` | Schemas and templates | ✅ |
| `requirements/source/` | Original `.docx` / `.xlsx` | ❌ client data |
| `design-system/figma-extract/` | Figma dumps | ❌ client data |
| `specs/`, `layouts/`, `output/` | Generated artifacts | ❌ client data |

## Quickstart

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r tools/requirements.txt
brew install pandoc

# then follow docs/01-environment-setup.md
```
