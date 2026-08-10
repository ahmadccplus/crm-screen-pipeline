#!/usr/bin/env python3
"""Verify that generated HTML uses only approved tokens and components.

Backs agent 6a. Exhaustive and instant — this is the half of the critic a regex
does better than a model. An LLM asked to check hex values against a token list
will miss some and you will never know which.

A hardcoded colour that happens to match a token exactly is still a defect: it
means the closed-vocabulary constraint was breached upstream, and it will not
survive a rebrand.

See docs/06-ui-kits.md and agents/06a-token-validator.md.

    python tools/validate_tokens.py
    python tools/validate_tokens.py --schema-only
"""
import argparse
import json
import re
import sys
from pathlib import Path

HEX = re.compile(r"#[0-9a-fA-F]{3,8}\b")
FUNC_COLOR = re.compile(r"\b(?:rgba?|hsla?)\s*\(", re.I)
DIMENSION = re.compile(r"\b\d+(?:\.\d+)?(?:px|rem|em)\b")
INLINE_STYLE = re.compile(r"""\sstyle\s*=\s*["']""", re.I)
CLASS_ATTR = re.compile(r"""\sclass\s*=\s*["']([^"']+)["']""", re.I)
DATA_COMPONENT = re.compile(r"""\sdata-component\s*=\s*["']([^"']+)["']""", re.I)
CSS_CLASS_DEF = re.compile(r"\.([A-Za-z_][\w-]*)")
INVENTORY_ID = re.compile(r"^###\s+`([^`]+)`", re.M)

CHECKS = (
    (HEX, "hex colour literal"),
    (FUNC_COLOR, "functional colour literal"),
    (DIMENSION, "dimension literal"),
    (INLINE_STYLE, "inline style attribute"),
)


def load_schema_check(tokens_path):
    """Structural validation of tokens.json: both layers, resolvable references."""
    findings = []
    tokens = json.loads(Path(tokens_path).read_text())

    for layer in ("primitive", "semantic"):
        if layer not in tokens:
            findings.append(f"tokens.json: missing '{layer}' layer")

    flat = {}
    for group, entries in (tokens.get("primitive") or {}).items():
        if isinstance(entries, dict):
            for name, value in entries.items():
                flat[f"primitive.{group}.{name}"] = value

    for name, value in (tokens.get("semantic") or {}).items():
        if isinstance(value, str) and value.startswith("{") and value.endswith("}"):
            ref = value[1:-1]
            if ref not in flat:
                findings.append(f"tokens.json: '{name}' references unknown '{ref}'")

    return findings, set(flat) | set(tokens.get("semantic") or {})


def known_classes(kit_paths):
    classes = set()
    for path in kit_paths:
        if path.exists():
            classes |= set(CSS_CLASS_DEF.findall(path.read_text()))
    return classes


def known_components(inventory_path):
    if not inventory_path.exists():
        return set()
    return set(INVENTORY_ID.findall(inventory_path.read_text()))


def scan(html_root, classes, components):
    findings = []
    for path in sorted(Path(html_root).rglob("*.html")):
        for lineno, line in enumerate(path.read_text().splitlines(), 1):
            for pattern, label in CHECKS:
                for match in pattern.finditer(line):
                    findings.append({"file": str(path), "line": lineno,
                                     "type": label, "found": match.group(0).strip()})

            if classes:
                for attr in CLASS_ATTR.findall(line):
                    for name in attr.split():
                        if name not in classes:
                            findings.append({"file": str(path), "line": lineno,
                                             "type": "unknown CSS class", "found": name})

            if components:
                for name in DATA_COMPONENT.findall(line):
                    if name not in components:
                        findings.append({"file": str(path), "line": lineno,
                                         "type": "component not in inventory", "found": name})
    return findings


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tokens", default="design-system/tokens.json")
    ap.add_argument("--inventory", default="design-system/component-inventory.md")
    ap.add_argument("--html", default="output/screens")
    ap.add_argument("--kits", nargs="*", default=["design-system/ui-kit-uci.css",
                                                  "design-system/ui-kit-bespoke.css"])
    ap.add_argument("--schema-only", action="store_true",
                    help="Validate tokens.json structure and stop.")
    ap.add_argument("--json", action="store_true", help="Emit output/validation-report.json.")
    args = ap.parse_args()

    schema_findings, _ = load_schema_check(args.tokens)

    if args.schema_only:
        for finding in schema_findings:
            print(f"  {finding}")
        print("tokens.json: ok" if not schema_findings
              else f"tokens.json: {len(schema_findings)} problem(s)")
        sys.exit(1 if schema_findings else 0)

    findings = scan(args.html,
                    known_classes([Path(k) for k in args.kits]),
                    known_components(Path(args.inventory)))

    report = {"status": "clean" if not (findings or schema_findings) else "defects",
              "schema": schema_findings,
              "findings": findings}

    if args.json:
        Path("output").mkdir(exist_ok=True)
        Path("output/validation-report.json").write_text(json.dumps(report, indent=2))

    for finding in schema_findings:
        print(f"  {finding}")
    for finding in findings:
        print(f"  {finding['file']}:{finding['line']}  "
              f"{finding['type']}: {finding['found']}")

    total = len(findings) + len(schema_findings)
    print(f"\n{'clean' if not total else f'{total} defect(s)'}")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
