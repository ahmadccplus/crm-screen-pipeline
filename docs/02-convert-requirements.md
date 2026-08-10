# 02 — Convert Requirements

Turn the Word BRD and Excel workflow spec into clean, versionable text **before any model sees
them**.

**Where:** local. **Time:** ~30 minutes including verification.

---

## Why this is deterministic

Four reasons a script does this and not an LLM:

1. **No hallucinated requirements.** A model summarising a BRD will smooth over ambiguity. A
   parser cannot.
2. **Reviewable diffs.** When the client revises the BRD in week six, `git diff` shows exactly
   what changed.
3. **Reproducibility.** Same input, same output, every time.
4. **It solves transport.** Markdown and JSON go anywhere — GitHub MCP, file upload, paste.

---

## Step 1 — BRD: Word → Markdown

```bash
pandoc requirements/source/brd.docx -t gfm --wrap=none -o requirements/brd.md
```

### ⚠️ Verify section numbering immediately

**Your entire traceability chain depends on BRD section IDs.** Every field and action in
`screen-spec.json` carries a `sourceRequirement` pointing at one. If the numbers vanish, the
pipeline produces untraceable output and the developer handoff is worthless.

```bash
grep -E '^#{1,4} ' requirements/brd.md | head -30
```

You want:

```
## 4.2 Case Management
### 4.2.1 Case Assignment
```

Not:

```
## Case Management
### Case Assignment
```

### If numbers are missing

Word's *automatic* list numbering lives in `numbering.xml`, and pandoc drops it. The reliable
fix:

1. Open `brd.docx` in Word
2. `Ctrl+A` (⌘A) → `Ctrl+C` (⌘C)
3. New blank document → **Edit → Paste Special → Unformatted Text**
4. Auto-numbers are now literal characters
5. Save as `brd-flat.docx` and re-run pandoc against it

### Fallback if pandoc is unavailable

`tools/convert_brd.py` uses `python-docx` and reads numbering from paragraph properties
directly:

```bash
python tools/convert_brd.py requirements/source/brd.docx requirements/brd.md
```

Lower fidelity on tables and images, correct on numbering.

### Post-conversion checks

```bash
wc -l requirements/brd.md                       # sanity: plausible length?
grep -c '^|' requirements/brd.md                # tables survived?
grep -nE '^\s*$' requirements/brd.md | wc -l    # excessive blank runs?
```

Skim the output. Requirements tables are the most common casualty — if a table collapsed into
prose, extract it to a separate Markdown file by hand.

---

## Step 2 — Workflow spec: Excel → JSON

```bash
python tools/convert_workflows.py \
  requirements/source/workflow-spec.xlsx \
  requirements/workflows.json
```

The script prints a row count per sheet:

```
{'Case Intake': 47, 'Assignment': 31, 'Approval': 22}
```

### Reading that output

| Symptom | Cause | Fix |
|---|---|---|
| A sheet shows **0 rows** | Merged or multi-row header cells | Pass `--header N` for that sheet |
| Column names are `Unnamed: 3` | Header row is not row 1 | Same — `--header N` |
| Far fewer rows than expected | Blank separator rows, or a filter left applied in Excel | Clear filters in Excel, re-export |

```bash
python tools/convert_workflows.py in.xlsx out.json --header 2
python tools/convert_workflows.py in.xlsx out.json --sheet "Case Intake" --header 3
```

### Inspect the shape

```bash
python -c "
import json; d=json.load(open('requirements/workflows.json'))
for s, rows in d.items():
    print(f'{s}: {len(rows)} rows')
    if rows: print('  cols:', list(rows[0].keys()))
"
```

**Record the column names.** You need them for
[`05-interaction-crosscheck.md`](05-interaction-crosscheck.md), where you map them to the
script's expected fields.

---

## Step 3 — Confirm the boundary held

```bash
git status --porcelain
```

`requirements/brd.md` and `requirements/workflows.json` must **not** appear. They are client
content and are `.gitignore`d.

---

## Output of this phase

| File | Feeds |
|---|---|
| `requirements/brd.md` | Agent ① `spec-compiler` |
| `requirements/workflows.json` | Agent ① and the phase 05 cross-check |

---

**Next:** [`03-figma-extraction.md`](03-figma-extraction.md)
