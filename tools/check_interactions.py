#!/usr/bin/env python3
"""Cross-check the Figma prototype's wiring against the Excel workflow spec.

Every difference is a requirements defect. This is the cheapest defect-finding on
the project — run it before generating a single screen.

Two extraction points are marked ADAPT. Set them to match your actual field and
column names, which you can list with:

    python -c "import json; d=json.load(open('requirements/workflows.json')); \\
               [print(s, '->', list(r[0].keys())) for s, r in d.items() if r]"

See docs/05-interaction-crosscheck.md.

    python tools/check_interactions.py > requirements/defects.md
"""
import argparse
import json
import sys


def load(path):
    try:
        with open(path) as fh:
            return json.load(fh)
    except FileNotFoundError:
        sys.exit(f"error: {path} not found")


def figma_edges(data):
    """ADAPT — match your Figma export's field names.

    Common alternatives: sourceName/destinationName, from/to,
    sourceNodeName/destinationNodeName.
    """
    records = data if isinstance(data, list) else data.get("interactions", [])
    edges = set()
    for item in records:
        if not isinstance(item, dict):
            continue
        source = item.get("sourceName") or item.get("from") or item.get("sourceNodeName")
        dest = item.get("destinationName") or item.get("to") or item.get("destinationNodeName")
        if source and dest:
            edges.add((str(source).strip(), str(dest).strip()))
    return edges


def spec_edges(data):
    """ADAPT — match your Excel column headers."""
    edges = set()
    for rows in data.values():
        for row in rows:
            source = row.get("Screen") or row.get("Current Screen") or row.get("From")
            dest = row.get("Next Screen") or row.get("Destination") or row.get("To")
            if source and dest:
                edges.add((str(source).strip(), str(dest).strip()))
    return edges


def section(title, edges):
    print(f"\n## {title}  ({len(edges)})\n")
    if not edges:
        print("  (none)")
        return
    for source, dest in sorted(edges):
        print(f"  - `{source}` -> `{dest}`")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--figma", default="design-system/figma-extract/03-interactions.json")
    ap.add_argument("--workflows", default="requirements/workflows.json")
    args = ap.parse_args()

    figma = figma_edges(load(args.figma))
    spec = spec_edges(load(args.workflows))

    if not figma:
        sys.exit("error: no edges extracted from the Figma file — adapt figma_edges().")
    if not spec:
        sys.exit("error: no edges extracted from the workflow spec — adapt spec_edges().")

    print("# Interaction cross-check\n")
    print(f"Figma prototype: {len(figma)} transitions")
    print(f"Workflow spec:   {len(spec)} transitions")
    print(f"Agreed:          {len(figma & spec)}")

    section("In Figma, not in spec", figma - spec)
    section("In spec, not in Figma", spec - figma)

    print("""
---

## Triage

Nothing above is noise. Each row is one of four things:

| Category | Meaning | Owner |
|---|---|---|
| Design ahead of spec | Designer solved something the BA has not written up | BA |
| Spec ahead of design | Requirement exists, was never designed | Designer |
| Naming mismatch | Same screen, different label in each artifact | You — normalise and re-run |
| Genuine contradiction | The two disagree on behaviour | Escalate |

Normalise naming mismatches first — they inflate the list and hide real findings.

A handful of mismatches plus two or three real findings is healthy. Zero usually
means one artifact was generated from the other and is not an independent check.
Dozens means the two have diverged and need reconciliation before generating.
""")


if __name__ == "__main__":
    main()
