# 04 — Drift Analysis

Find the gap between the design system as documented and the design as actually built.

**Where:** local. **Time:** ~45 minutes including the human pass.

---

## What this is actually for

Once the Figma extract is split, `01-variables-styles.json` **is** the curated token set —
published variables and styles are already the canonical system. So the frequency pass is not
about reduction.

It answers a better question:

> **Which values appear frequently in real screens but do not exist in the token system?**

Those are genuine patterns the design system never captured. The generator will hit them, and
if they are not in `tokens.json` it will have no way to express them.

The pass also tells you how healthy the design system really is — which determines how much
human curation phase 06 needs.

---

## Step 1 — Run the analyser

Shape-agnostic: it walks whatever structure the dump has and handles both hex strings and
Figma's `{r,g,b,a}` float format.

```bash
python tools/analyze_drift.py \
  design-system/figma-extract/04-layer-trees.json \
  > design-system/drift-report.txt

head -40 design-system/drift-report.txt
```

Output is grouped and frequency-ranked:

```
## color  (43 distinct)
    412  #1A5276
    388  #FFFFFF
    201  #F4F6F7
      2  #1B4F72
      1  #1A5277   <-- single use, likely accidental
```

---

## Step 2 — Read it

| Frequency | Meaning | Action |
|---|---|---|
| Hundreds of uses | **Canon.** Confirm present in `01-variables-styles.json` | Must be a token |
| 10–50 uses | A real but possibly undocumented pattern | Investigate — likely a missing token |
| 1–2 uses | Residue — a detached instance or a designer's slip | Ignore |

The rows that matter are **high-frequency values absent from the variables file.** List them
explicitly:

```bash
python tools/analyze_drift.py design-system/figma-extract/04-layer-trees.json \
  --tokens design-system/figma-extract/01-variables-styles.json \
  --min-count 10 \
  > design-system/drift-gaps.txt
```

Each line is a decision for phase 06: **add it as a token, or map it to an existing one.**

---

## Step 3 — Health check

| Signal | Healthy | Concerning |
|---|---|---|
| Distinct colours | < 40 | > 60 — the system is looser than it looks |
| Spacing values | All on a 4 / 8px grid | Strays like `13`, `27` — almost always errors |
| Font sizes | 6–10 distinct | > 15 — no real type scale |
| Corner radii | 2–4 distinct | > 8 |
| Effects / shadows | 2–5 distinct | > 10 |

```bash
grep -A40 '^## spacing' design-system/drift-report.txt | awk '{print $2}' \
  | grep -E '^[0-9]+$' | awk '$1 % 4 != 0 {print "off-grid:", $1}'
```

**If several checks land in the "concerning" column,** the design system is less structured
than it appears and phase 06 needs a stricter human pass — expect to *decide* the token set
rather than transcribe it.

---

## Step 4 — Record the outcome

Append to `docs/buildability-report.md`:

- Number of distinct values per category
- High-frequency values missing from the token system
- Off-grid spacing values
- Your health verdict, in one sentence

This matters later. When a generated screen looks subtly wrong, the first question is always
whether the token set was complete.

---

## Output of this phase

| File | Purpose |
|---|---|
| `design-system/drift-report.txt` | Full frequency ranking, all categories |
| `design-system/drift-gaps.txt` | High-frequency values missing from the token system |

Both are `.gitignore`d — they are derived from client design data.

---

**Next:** [`05-interaction-crosscheck.md`](05-interaction-crosscheck.md)
