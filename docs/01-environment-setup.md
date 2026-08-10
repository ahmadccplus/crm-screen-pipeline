# 01 — Environment Setup

**Where:** your firm laptop. **Time:** ~15 minutes.

---

## Prerequisites

| Tool | Purpose | Install |
|---|---|---|
| Python 3.10+ | Converters and validators | Preinstalled on macOS, or `brew install python` |
| pandoc | Word → Markdown | `brew install pandoc` |
| git | Version control | Preinstalled with Xcode CLI tools |
| A browser | Visual QA | Any |

Firm laptops often restrict Homebrew. If `brew install pandoc` fails, use the signed installer
from pandoc.org, or skip pandoc and use the `python-docx` fallback in
[`02-convert-requirements.md`](02-convert-requirements.md).

## 1. Clone and enter

```bash
git clone <this-repo-url> crm-pipeline
cd crm-pipeline
```

## 2. Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r tools/requirements.txt
```

Verify:

```bash
python -c "import docx, openpyxl, pandas; print('ok')"
pandoc --version | head -1
```

## 3. Create the working directories

These are `.gitignore`d — they hold client data and must exist locally only.

```bash
mkdir -p requirements/source \
         design-system/{figma-extract,reference,components} \
         specs layouts output/{screens/uci,screens/bespoke,compare}
```

## 4. Place your inputs

```
requirements/source/
  brd.docx
  workflow-spec.xlsx

design-system/figma-extract/
  01-variables-styles.json      # the canonical token source
  02-components-variants.json   # published components and their variants
  03-interactions.json          # frame transitions and prototype wiring
  04-layer-trees.json           # the large one — reference only, never in agent context

design-system/reference/
  *.png                          # @2x exports of every Figma screen
```

## 5. Confirm nothing sensitive is tracked

**Run this before your first commit and after adding any file.**

```bash
git status --porcelain
git check-ignore -v requirements/source/brd.docx \
                    design-system/figma-extract/04-layer-trees.json
```

The first command must show no client files. The second must print a matching `.gitignore`
rule for each path. If either fails, stop and read
[`10-data-handling.md`](10-data-handling.md).

## 6. Directory reference

| Path | Contents | Tracked |
|---|---|---|
| `docs/` | This documentation | ✅ |
| `agents/` | Agent instructions for AI Studio | ✅ |
| `tools/` | Converters and validators | ✅ |
| `requirements/source/` | Original `.docx` / `.xlsx` | ❌ |
| `requirements/` | `brd.md`, `workflows.json` | ❌ |
| `design-system/figma-extract/` | Figma dumps | ❌ |
| `design-system/` | `tokens.json`, `ui-kit-*.css`, `component-inventory.md` | ❌ |
| `specs/` | `screen-spec.json`, `dynamics-map.json` | ❌ (schemas ✅) |
| `layouts/` | Semantic IR per screen | ❌ |
| `output/` | Generated HTML | ❌ |

---

**Next:** [`02-convert-requirements.md`](02-convert-requirements.md)
