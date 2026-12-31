#!/usr/bin/env python3
"""Create a validated XLSX question bank; platform import compatibility requires a separate test.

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


def validate_questions(questions: list[dict], expected_count: int = 10) -> list[dict]:
    if type(expected_count) is not int or expected_count < 1:
        raise ValueError("Expected count must be a positive integer.")
    if not isinstance(questions, list) or len(questions) != expected_count:
        raise ValueError(f"Expected exactly {expected_count} questions.")
    validated = []
    for i, item in enumerate(questions, 1):
        if not isinstance(item, dict):
            raise ValueError(f"Question {i}: expected an object.")
        row = {}
        for key in ("question", "answer1", "answer2", "answer3", "answer4", "explanation"):
            value = item.get(key)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Question {i}: {key} must be nonempty text.")
            row[key] = value.strip()
        if len({row[f"answer{n}"] for n in range(1, 5)}) != 4:
            raise ValueError(f"Question {i}: four distinct choices required.")
        correct = item.get("correct")
        if type(correct) is not int or not 1 <= correct <= 4:
            raise ValueError(f"Question {i}: correct must be an integer 1–4.")
        time_limit = item.get("time_limit", 60)
        if type(time_limit) is not int or time_limit < 1:
            raise ValueError(f"Question {i}: time_limit must be a positive integer.")
        row.update(correct=correct, time_limit=time_limit)
        validated.append(row)
    return validated


def create_xlsx(questions: list[dict], output_path: Path, *, expected_count: int = 10) -> None:
    questions = validate_questions(questions, expected_count)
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

    # The worksheet stores teacher-provided text, not executable formulas.
    for row in ws.iter_rows(min_row=2):
        for cell in row[:5] + row[7:8]:
            cell.data_type = "s"

    header_fill = PatternFill("solid", fgColor="FFE699")
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = header_fill

    widths = [45, 28, 28, 28, 28, 16, 12, 48]
    for index, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(index)].width = width

    ws.freeze_panes = "A2"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation preserves existing teacher question banks.
    with output_path.open("xb") as output:
        try:
            wb.save(output)
        except Exception:
            output.close()
            output_path.unlink()
            raise


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_json", type=Path)
    parser.add_argument("output_xlsx", type=Path)
    parser.add_argument("--count", type=int, default=10, help="Expected question count (default: 10).")
    args = parser.parse_args()

    try:
        questions = json.loads(args.input_json.read_text(encoding="utf-8"))
        create_xlsx(questions, args.output_xlsx, expected_count=args.count)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
