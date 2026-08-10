#!/usr/bin/env python3
"""Frequency-rank every visual value in a Figma layer-tree dump.

Shape-agnostic: walks whatever structure the export has and handles both hex
strings and Figma's {r,g,b,a} float format.

Frequency separates the system from the noise. A colour used 400 times is canon;
one used once is residue. The interesting rows are high-frequency values that are
NOT in the variables file — real patterns the design system never captured.

See docs/04-drift-analysis.md.

    python tools/analyze_drift.py 04-layer-trees.json
    python tools/analyze_drift.py 04-layer-trees.json --tokens 01-variables-styles.json --min-count 10
"""
import argparse
import json
import re
from collections import Counter

CATEGORIES = ("color", "fontFamily", "fontSize", "fontWeight", "lineHeight",
              "letterSpacing", "spacing", "radius", "effect")

SPACING_KEYS = ("paddingLeft", "paddingRight", "paddingTop", "paddingBottom",
                "itemSpacing", "counterAxisSpacing")

STYLE_KEYS = (("fontFamily", "fontFamily"), ("fontSize", "fontSize"),
              ("fontWeight", "fontWeight"), ("lineHeightPx", "lineHeight"),
              ("letterSpacing", "letterSpacing"))

HEX = re.compile(r"^#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")


def hexify(colour):
    """Figma {r,g,b,a} floats -> #RRGGBB, with alpha noted when not opaque."""
    if not isinstance(colour, dict):
        return None
    try:
        r, g, b = (round(colour[k] * 255) for k in ("r", "g", "b"))
    except (KeyError, TypeError):
        return None

    base = f"#{r:02X}{g:02X}{b:02X}"
    alpha = colour.get("a", 1)
    return base if alpha >= 0.999 else f"{base} @{alpha:.2f}"


def walk(node, counters):
    if isinstance(node, dict):
        for paint in (node.get("fills") or []) + (node.get("strokes") or []):
            if isinstance(paint, dict) and paint.get("visible", True):
                if (value := hexify(paint.get("color"))):
                    counters["color"][value] += 1

        style = node.get("style") or {}
        for src, dst in STYLE_KEYS:
            if src in style:
                counters[dst][style[src]] += 1

        for key in SPACING_KEYS:
            if key in node and isinstance(node[key], (int, float)):
                counters["spacing"][node[key]] += 1

        if isinstance(node.get("cornerRadius"), (int, float)):
            counters["radius"][node["cornerRadius"]] += 1
        for radius in (node.get("rectangleCornerRadii") or []):
            counters["radius"][radius] += 1

        for effect in (node.get("effects") or []):
            if isinstance(effect, dict) and effect.get("visible", True):
                counters["effect"][json.dumps(
                    {k: effect.get(k) for k in ("type", "radius", "offset", "spread")},
                    sort_keys=True)] += 1

        for value in node.values():
            walk(value, counters)

    elif isinstance(node, list):
        for value in node:
            walk(value, counters)


def collect_known(node, known):
    """Pull every hex-like string out of the variables/styles file."""
    if isinstance(node, dict):
        if (value := hexify(node.get("color") if "color" in node else None)):
            known.add(value.split(" ")[0].upper())
        for value in node.values():
            collect_known(value, known)
    elif isinstance(node, list):
        for value in node:
            collect_known(value, known)
    elif isinstance(node, str) and HEX.match(node):
        known.add(node.upper() if len(node) > 4 else node.upper())


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("layer_trees")
    ap.add_argument("--tokens", help="Variables/styles file — report only values missing from it.")
    ap.add_argument("--min-count", type=int, default=1,
                    help="Suppress values used fewer than this many times.")
    args = ap.parse_args()

    counters = {name: Counter() for name in CATEGORIES}
    with open(args.layer_trees) as fh:
        walk(json.load(fh), counters)

    known = set()
    if args.tokens:
        with open(args.tokens) as fh:
            collect_known(json.load(fh), known)
        print(f"# Drift gaps — values used >= {args.min_count} times "
              f"and absent from {args.tokens}")
        print(f"# ({len(known)} known colour values loaded)\n")

    for name, counter in counters.items():
        rows = [(value, count) for value, count in counter.most_common()
                if count >= args.min_count]

        if args.tokens and name == "color":
            rows = [(v, c) for v, c in rows if v.split(" ")[0].upper() not in known]

        print(f"\n## {name}  ({len(rows)} shown / {len(counter)} distinct)")
        if not rows:
            print("   (none)")
        for value, count in rows:
            note = "   <-- single use, likely accidental" if count == 1 else ""
            print(f"{count:>7}  {value}{note}")

    if not args.tokens:
        spacing = [v for v in counters["spacing"] if isinstance(v, (int, float)) and v % 4]
        if spacing:
            print(f"\n## off-grid spacing (not a multiple of 4)\n   {sorted(spacing)}")

        print("\n## health check")
        for name, healthy in (("color", 40), ("fontSize", 15),
                              ("radius", 8), ("effect", 10)):
            count = len(counters[name])
            verdict = "ok" if count <= healthy else f"CONCERNING (> {healthy})"
            print(f"   {name:<14} {count:>4} distinct   {verdict}")


if __name__ == "__main__":
    main()
