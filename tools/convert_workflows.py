#!/usr/bin/env python3
"""Convert the Excel workflow specification to JSON.

Deterministic — no model involved. See docs/02-convert-requirements.md.

    python tools/convert_workflows.py in.xlsx out.json
    python tools/convert_workflows.py in.xlsx out.json --header 2
    python tools/convert_workflows.py in.xlsx out.json --sheet "Case Intake" --header 3
"""
import argparse
import json
import sys

import pandas as pd


def convert(src, dest, header=0, only_sheet=None):
    xl = pd.ExcelFile(src)
    sheets = [only_sheet] if only_sheet else xl.sheet_names

    out = {}
    for sheet in sheets:
        if sheet not in xl.sheet_names:
            sys.exit(f"error: no sheet named {sheet!r}. Available: {xl.sheet_names}")

        df = xl.parse(sheet, header=header).dropna(how="all")
        df.columns = [str(c).strip() for c in df.columns]
        out[sheet] = df.where(df.notna(), None).to_dict("records")

    with open(dest, "w") as fh:
        json.dump(out, fh, indent=2, default=str)

    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("dest")
    ap.add_argument("--header", type=int, default=0,
                    help="0-indexed header row. Raise it if columns come out as 'Unnamed: N'.")
    ap.add_argument("--sheet", help="Convert a single sheet instead of all of them.")
    args = ap.parse_args()

    out = convert(args.source, args.dest, args.header, args.sheet)

    print(f"wrote {args.dest}")
    for sheet, rows in out.items():
        cols = list(rows[0].keys()) if rows else []
        print(f"  {sheet}: {len(rows)} rows")
        print(f"    columns: {cols}")

        if not rows:
            print("    ^ 0 rows — likely a merged or multi-row header. Try --header 1 or 2.")
        elif any(c.startswith("Unnamed:") for c in cols):
            print("    ^ unnamed columns — the header row is not where --header says it is.")


if __name__ == "__main__":
    main()
