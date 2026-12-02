#!/usr/bin/env python3
"""Format supplied reference metadata without network or a citation database."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from academic_citation_skill import Author, Reference, APAFormatter, MLAFormatter, ChicagoFormatter, IEEEFormatter, GBT7714Formatter, HarvardFormatter

FORMATTERS = {"apa": APAFormatter, "mla": MLAFormatter, "chicago": ChicagoFormatter, "ieee": IEEEFormatter, "gbt7714": GBT7714Formatter, "harvard": HarvardFormatter}

def format_reference(data, style="apa"):
    if not isinstance(data, dict) or not isinstance(data.get("title"), str) or not data["title"].strip():
        raise ValueError("title is required")
    if not isinstance(data.get("year"), int) or isinstance(data["year"], bool):
        raise ValueError("year must be an integer supplied by the user or a verified source")
    value = dict(data)
    value.setdefault("id", "reference-1")
    value.setdefault("type", "journal_article")
    value["authors"] = [Author(**author) for author in data.get("authors", [])]
    reference = Reference(**value)
    return FORMATTERS[style]().format_bibliography_entry(reference)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--style", choices=FORMATTERS, default="apa")
    args = parser.parse_args()
    text = format_reference(json.loads(args.input.read_text(encoding="utf-8-sig")), args.style)
    with args.output.open("x", encoding="utf-8") as target:
        target.write(text + "\n")
    print(json.dumps({"ok": True, "output": str(args.output.resolve()), "style": args.style, "citation": text, "networkUsed": False}, ensure_ascii=False))

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(json.dumps({"ok": False, "error": str(error)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(2)
