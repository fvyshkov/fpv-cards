#!/usr/bin/env python3
"""
Builds data.json + index.html for the Hebrew↔Russian flashcard trainer
from /Users/mac/med/fpv/ICD-LEARNING/00_ГЛОССАРИЙ_иврит-русский.md
"""
import json
import re
from pathlib import Path

GLOSSARY = Path("/Users/mac/med/fpv/ICD-LEARNING/00_ГЛОССАРИЙ_иврит-русский.md")
OUT_DIR = Path("/Users/mac/med/fpv/cards")
OUT_JSON = OUT_DIR / "data.json"
OUT_HTML = OUT_DIR / "index.html"
TEMPLATE = OUT_DIR / "index.template.html"


def parse_glossary(text: str):
    """Walk markdown. For each `## N. <Category>` section, parse the 4-col table."""
    cards = []
    # Sections look like:  ## 1. Органы и организации   →   ## 9. Прочие технические термины
    section_pat = re.compile(r"^## (\d+)\. (.+)$", re.MULTILINE)
    matches = list(section_pat.finditer(text))
    for i, m in enumerate(matches):
        cat_num = int(m.group(1))
        cat_name = m.group(2).strip()
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        block = text[start:end]

        for line in block.splitlines():
            line = line.strip()
            if not line.startswith("|"):
                continue
            # Skip separator rows
            if line.startswith("|---") or set(line) <= {"|", "-", " ", ":"}:
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) != 4:
                continue
            he, translit, ru, note = cells
            # Skip header row
            if he == "Иврит / Сокращение" or "Русский перевод" in ru:
                continue
            if set(he) <= {"-", " "}:
                continue
            cards.append({
                "he": he,
                "translit": translit,
                "ru": ru,
                "note": note,
                "category": cat_name,
                "cat_num": cat_num,
            })
    return cards


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    text = GLOSSARY.read_text(encoding="utf-8")
    cards = parse_glossary(text)
    print(f"parsed {len(cards)} cards")
    # Group counts
    from collections import Counter
    by_cat = Counter(c["category"] for c in cards)
    for cat, n in by_cat.items():
        print(f"  {n:3d}  {cat}")
    OUT_JSON.write_text(json.dumps(cards, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {OUT_JSON}")

    if TEMPLATE.exists():
        tpl = TEMPLATE.read_text(encoding="utf-8")
        # Compact JSON for embedding (no indent, no spaces) — saves ~30 KB.
        embedded = json.dumps(cards, ensure_ascii=False, separators=(",", ":"))
        html = tpl.replace("__DATA_JSON__", embedded)
        OUT_HTML.write_text(html, encoding="utf-8")
        print(f"wrote {OUT_HTML}  ({len(html):,} bytes)")
    else:
        print(f"!! template not found at {TEMPLATE}")


if __name__ == "__main__":
    main()
