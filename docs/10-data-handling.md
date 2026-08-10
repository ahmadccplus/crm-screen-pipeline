# 10 — Data Handling

Rules for this repository. Read before adding any file.

---

## The boundary

**This repository holds method, tooling, and agent instructions. It holds no client data.**

The boundary is enforced structurally in [`.gitignore`](../.gitignore) rather than by
discipline, because procedural rules fail under schedule pressure and structural ones do not.

| Committed ✅ | Never committed ❌ |
|---|---|
| `docs/` | `requirements/source/` — original `.docx` / `.xlsx` |
| `agents/` | `requirements/brd.md`, `workflows.json` |
| `tools/` | `design-system/figma-extract/` |
| `*.schema.json`, `*.template.md` | `design-system/reference/` — screenshots |
| `.gitignore`, `README.md` | `tokens.json`, `ui-kit-*.css`, `component-inventory.md` |
| | `specs/`, `layouts/`, `output/` |
| | `drift-report.txt`, `defects.md`, `buildability-report.md` |

Derived artifacts are excluded too. A token file is client design IP; a buildability report
names client systems and costs.

---

## Verify before every commit

```bash
git status --porcelain
git diff --cached --name-only
```

Ad-hoc paths:

```bash
git check-ignore -v <path>     # prints the matching rule, or exits 1 if NOT ignored
```

Exit code 1 means the file **would be committed**. Add a rule before continuing.

---

## If client data was committed

`git rm --cached` is **not sufficient** — the content stays in history.

1. Stop. Do not push.
2. Not yet pushed → `git reset --soft HEAD~1`, fix `.gitignore`, re-commit.
3. Already pushed → treat as a disclosure. Notify whoever owns data incidents at the firm before
   attempting remediation. Rewriting history on a shared remote is a decision for them, not for
   you.
4. Add the `.gitignore` rule that would have prevented it.

---

## Two repositories

Do not confuse them.

| | **This repo** | **Pipeline repo** |
|---|---|---|
| Hosting | General-purpose GitHub, private | Firm-controlled GitHub Enterprise |
| Contents | Method, tooling, agent instructions | Working inputs and generated outputs |
| Client data | Never | Yes — that is its purpose |
| Read by agents | No | Yes, via GitHub MCP |

The "repo as bridge" pattern in [`07-ai-studio-agents.md`](07-ai-studio-agents.md) refers to
the **pipeline repo**. Never point the GitHub MCP connector at this one.

---

## Tool policy

| Tool | Status | Reasoning |
|---|---|---|
| Figma's built-in AI agent | ✅ | First-party. Figma already holds the file |
| Copy as SVG, frame export | ✅ | Manual, zero network |
| Figma REST API + PAT | ✅ | First-party. Same data flow as the MCP |
| Firm AI Studio | ✅ | Sanctioned runtime |
| pandoc, python-docx, openpyxl | ✅ | Local, offline, no egress |
| Community Figma plugins | ❌ | Untrusted code, full file read, network egress |
| Third-party design-to-code services | ❌ | New data processor |
| Public LLM APIs on client content | ❌ | Unless firm-approved for this engagement |

**The test:** does this send client data somewhere that does not already hold it? If yes, it
needs approval before use, not after.

---

## Screenshots and demos

`design-system/reference/*.png` are client design assets. They are `.gitignore`d and must not
be pasted into general-purpose chat tools, issue trackers, or slide decks outside the
engagement.

The comparison pages in `output/compare/` render client screens. Share them through
engagement-approved channels only.
