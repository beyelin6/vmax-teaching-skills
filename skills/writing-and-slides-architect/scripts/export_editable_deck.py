#!/usr/bin/env python3
"""Export structured slide JSON into Canva Bulk-Create CSV and Google Slides JSON.

Used for Option B (editable slides workflow) when teachers request Canva or
Google Slides output instead of the default PNG ZIP + compressed PDF pipeline.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

CSV_HEADERS = [
    "slide_number",
    "module",
    "layout_type",
    "title",
    "left_col_or_body",
    "right_col_or_advanced",
    "image_prompt",
    "typography_dna",
    "speaker_notes",
]


def export_deck(deck_name: str, slides: list[dict], out_dir: Path) -> tuple[Path, Path]:
    """Write a single deck to Canva-compatible CSV and Google Slides JSON."""
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / f"{deck_name}_canva.csv"
    gslides_path = out_dir / f"{deck_name}_gslides.json"

    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        writer.writeheader()
        for idx, slide in enumerate(slides, start=1):
            writer.writerow(
                {
                    "slide_number": slide.get("slide_number", idx),
                    "module": slide.get("module", ""),
                    "layout_type": slide.get("layout_type", "two_column"),
                    "title": slide.get("title", ""),
                    "left_col_or_body": slide.get("left_col_or_body", ""),
                    "right_col_or_advanced": slide.get("right_col_or_advanced", ""),
                    "image_prompt": slide.get("image_prompt", ""),
                    "typography_dna": slide.get("typography_dna", "T01/T02"),
                    "speaker_notes": slide.get("speaker_notes", ""),
                }
            )

    gslides_payload = {
        "deck_name": deck_name,
        "aspect_ratio": "16:9",
        "slides": [
            {
                "index": slide.get("slide_number", idx),
                "module": slide.get("module", ""),
                "layout": slide.get("layout_type", "two_column"),
                "title": slide.get("title", ""),
                "body_left": slide.get("left_col_or_body", ""),
                "body_right": slide.get("right_col_or_advanced", ""),
                "speaker_notes": slide.get("speaker_notes", ""),
                "visual_prompt": slide.get("image_prompt", ""),
            }
            for idx, slide in enumerate(slides, start=1)
        ],
    }
    gslides_path.write_text(
        json.dumps(gslides_payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return csv_path, gslides_path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Export structured lesson JSON to Canva CSV & Google Slides JSON."
    )
    parser.add_argument("input_json", type=Path, help="Path to structured decks JSON")
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output folder (defaults to <input_json parent>/editable_exports)",
    )
    args = parser.parse_args()

    if not args.input_json.exists():
        print(f"錯誤：找不到輸入檔 {args.input_json}", file=sys.stderr)
        return 2

    data = json.loads(args.input_json.read_text(encoding="utf-8-sig"))
    decks = data.get("decks", {})
    if not isinstance(decks, dict) or not decks:
        print("錯誤：JSON 中缺少有效的 decks 欄位", file=sys.stderr)
        return 1

    out_dir = args.out or (args.input_json.parent / "editable_exports")
    for deck_name, slides in decks.items():
        if isinstance(slides, list) and slides:
            csv_p, gs_p = export_deck(deck_name, slides, out_dir)
            print(f"  📝 {deck_name} ({len(slides)} 頁) -> {csv_p.name} + {gs_p.name}")

    print(f"✅ 可編輯匯出完成：{out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
