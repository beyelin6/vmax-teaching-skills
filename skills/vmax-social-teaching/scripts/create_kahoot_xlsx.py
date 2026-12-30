#!/usr/bin/env python3
"""Create a Kahoot/Quizizz-compatible XLSX question bank.

Input JSON shape:
[
  {
    "question": "...",
    "answer1": "...",
    "answer2": "...",
    "answer3": "...",
    "answer4": "...",
    "correct": 1,
    "time_limit": 60,
    "explanation": "..."
  }
]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter


HEADERS = [
    "Question",
    "Answer 1",
    "Answer 2",
    "Answer 3",
    "Answer 4",
    "Correct Answer",
    "Time Limit",
    "Explanation",
]


def create_xlsx(questions: list[dict], output_path: Path) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Kahoot題庫"
    ws.append(HEADERS)

    for item in questions:
        ws.append(
            [
                item.get("question", ""),
                item.get("answer1", ""),
                item.get("answer2", ""),
                item.get("answer3", ""),
                item.get("answer4", ""),
                item.get("correct", ""),
                item.get("time_limit", 60),
                item.get("explanation", ""),
            ]
        )

    header_fill = PatternFill("solid", fgColor="FFE699")
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = header_fill

    widths = [45, 28, 28, 28, 28, 16, 12, 48]
    for index, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(index)].width = width

    ws.freeze_panes = "A2"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_json", type=Path)
    parser.add_argument("output_xlsx", type=Path)
    args = parser.parse_args()

    questions = json.loads(args.input_json.read_text(encoding="utf-8"))
    if len(questions) != 10:
        raise SystemExit("Expected exactly 10 questions.")
    create_xlsx(questions, args.output_xlsx)


if __name__ == "__main__":
    main()
