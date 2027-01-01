#!/usr/bin/env python3
"""Automated quality linter for writing-and-slides-architect outputs.

Checks:
  1. Taiwan Traditional Chinese usage ("臺灣" lock, simplified/mainland terms)
  2. Banned AI clichés & stray citation markers ([cite], [1])
  3. Grade word-count bounds (G1-G6) & anti-arrow-summary lock on full_samples
  4. Low-grade (G1-G3) overage idiom warnings
  5. Student privacy lock (no teacher notes, answers, or Rubrics in student_* files/decks)
  6. Worksheet scaffold lock (no full essay >120 chars or answers stuffed in worksheet)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

TEXT_EXTENSIONS = {".md", ".txt", ".json", ".html", ".htm"}

GRADE_LIMITS: dict[str, tuple[int, int]] = {
    "G1": (60, 100),
    "G2": (100, 180),
    "G3": (200, 280),
    "G4": (280, 380),
    "G5": (400, 500),
    "G6": (500, 650),
}

BANNED_AI_CLICHES = [
    "字裡行間",
    "晶瑩剔透",
    "不向命運低頭",
    "心裡的小兔子",
    "湧上一股暖流",
    "映入眼簾",
    "獲益匪淺",
    "猶如一面鏡子",
    "白駒過隙",
    "無與倫比",
]

LOW_GRADE_OVERAGE_TERMS = [
    "綠意盎然",
    "風光明媚",
    "一望無際",
    "滿載而歸",
    "大開眼界",
]

STUDENT_FORBIDDEN_TERMS = [
    "教師備註",
    "教學提示",
    "標準答案",
    "參考答案",
    "評分規準",
    "Rubrics",
]

MAINLAND_OR_SIMPLIFIED_TERMS = {
    "心里": "心裡",
    "里面": "裡面",
    "计划": "計畫",
    "視頻": "影片",
    "视频": "影片",
    "信息": "資訊",
    "優化": "最佳化／調整",
    "优化": "最佳化／調整",
    "軟件": "軟體",
    "软件": "軟體",
    "硬件": "硬體",
    "鼠標": "滑鼠",
    "鼠标": "滑鼠",
}

CITE_PATTERN = re.compile(r"\[cite[^\]]*\]|(?<!\")\[\d{1,2}\](?!\")")
ARROW_SUMMARY_PATTERN = re.compile(r"【總】.*(?:→|->).*【分")


def count_cjk_chars(text: str) -> int:
    """Count CJK characters and Chinese punctuation for essay length checks."""
    return len(re.findall(r"[\u4e00-\u9fff，。！？、；：「」『』（）]", text))


def is_student_file(path: Path) -> bool:
    """Return True if filename or parent folder belongs to student deliverables."""
    joined = "/".join(p.lower() for p in path.parts)
    return "student_" in joined or "學生ipad" in joined or "學生版" in joined or "02_學生探索版" in joined


def lint_lines(path: Path, lines: list[str], grade: str) -> list[str]:
    """Scan lines of a single file and return formatted violation messages."""
    issues: list[str] = []
    student_target = is_student_file(path)
    is_low_grade = grade in {"G1", "G2", "G3"}

    for idx, line in enumerate(lines, start=1):
        if "台灣" in line:
            issues.append(f"{path}:{idx} [用字統一] 發現「台灣」，請統一改為「臺灣」")
        for term, replacement in MAINLAND_OR_SIMPLIFIED_TERMS.items():
            if term in line:
                issues.append(
                    f"{path}:{idx} [簡繁/用語] 發現「{term}」，建議改為「{replacement}」"
                )
        for cliche in BANNED_AI_CLICHES:
            if cliche in line:
                issues.append(f"{path}:{idx} [去AI味] 發現禁用八股詞「{cliche}」")
        for match in CITE_PATTERN.finditer(line):
            issues.append(f"{path}:{idx} [乾淨視覺] 發現引用標記「{match.group(0)}」")
        if is_low_grade:
            for overage in LOW_GRADE_OVERAGE_TERMS:
                if overage in line:
                    issues.append(
                        f"{path}:{idx} [低年級超齡詞] {grade} 不建議使用「{overage}」，請改為具體畫面描寫"
                    )
        if student_target:
            for term in STUDENT_FORBIDDEN_TERMS:
                if term in line:
                    issues.append(
                        f"{path}:{idx} [學生版隱私鎖] 學生版檔案不得出現「{term}」"
                    )
    return issues


def iter_strings(node: object) -> list[str]:
    """Flatten all string values inside a nested dict/list structure."""
    result: list[str] = []
    if isinstance(node, str):
        result.append(node)
    elif isinstance(node, dict):
        for val in node.values():
            result.extend(iter_strings(val))
    elif isinstance(node, list):
        for item in node:
            result.extend(iter_strings(item))
    return result


def check_structured_json(path: Path, explicit_grade: str) -> list[str]:
    """Validate full_samples, student_* privacy, and worksheet scaffold locks in JSON."""
    issues: list[str] = []
    if path.suffix.lower() != ".json":
        return issues
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return issues
    if not isinstance(data, dict):
        return issues

    grade = explicit_grade or str(data.get("meta", {}).get("grade", "")).upper()

    # 1. Full samples word count & anti-summary arrow check
    samples = data.get("full_samples", [])
    if isinstance(samples, list):
        for item in samples:
            if isinstance(item, dict) and isinstance(item.get("text"), str):
                label = item.get("label", "未命名範文")
                text = item["text"]
                if ARROW_SUMMARY_PATTERN.search(text):
                    issues.append(
                        f"{path} [範文完整鎖] {label} 疑似使用箭頭摘要拼圖，請保留完整範文"
                    )
                if grade in GRADE_LIMITS:
                    min_len, max_len = GRADE_LIMITS[grade]
                    length = count_cjk_chars(text)
                    if length < min_len or length > max_len:
                        issues.append(
                            f"{path} [字數配速] {label} 為 {length} 字，"
                            f"不在 {grade} 標準區間 ({min_len}–{max_len} 字) 內"
                        )

    # 2. Student decks privacy lock
    decks = data.get("decks", {})
    if isinstance(decks, dict):
        for deck_name, slides in decks.items():
            if deck_name.lower().startswith("student") and isinstance(slides, list):
                for slide in slides:
                    if not isinstance(slide, dict):
                        continue
                    s_num = slide.get("slide_number", "?")
                    notes = str(slide.get("speaker_notes", "")).strip()
                    if notes:
                        issues.append(
                            f"{path} [學生版隱私鎖] {deck_name} 第 {s_num} 頁含有 speaker_notes（學生版須留空）"
                        )
                    joined_text = " ".join(iter_strings(slide))
                    for term in STUDENT_FORBIDDEN_TERMS:
                        if term in joined_text:
                            issues.append(
                                f"{path} [學生版隱私鎖] {deck_name} 第 {s_num} 頁不得出現「{term}」"
                            )

    # 3. Worksheet scaffold lock (no full essay >120 CJK chars or answers)
    worksheet = data.get("worksheet")
    if isinstance(worksheet, dict):
        for s_val in iter_strings(worksheet):
            if count_cjk_chars(s_val) > 120:
                issues.append(
                    f"{path} [學習單定位鎖] worksheet 出現超過 120 字長段落，學習單僅作構思鷹架，不得塞入整篇作文"
                )
            for term in ("標準答案", "參考答案", "全文範文"):
                if term in s_val:
                    issues.append(
                        f"{path} [學習單定位鎖] worksheet 不得預填「{term}」"
                    )

    return issues


def collect_files(target: Path) -> list[Path]:
    """Collect text files from a file or directory."""
    if target.is_file():
        return [target]
    return sorted(
        p for p in target.rglob("*") if p.is_file() and p.suffix.lower() in TEXT_EXTENSIONS
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Lint writing-and-slides-architect scripts and worksheets."
    )
    parser.add_argument("target", type=Path, help="File or directory to scan")
    parser.add_argument(
        "--grade",
        choices=sorted(GRADE_LIMITS),
        default="",
        help="Optional grade (G1-G6) to validate word counts and low-grade vocabulary",
    )
    args = parser.parse_args()

    if not args.target.exists():
        print(f"錯誤：找不到路徑 {args.target}", file=sys.stderr)
        return 2

    files = collect_files(args.target)
    if not files:
        print(f"警告：{args.target} 中沒有可掃描的文字檔案。")
        return 0

    all_issues: list[str] = []
    for file_path in files:
        content = file_path.read_text(encoding="utf-8-sig", errors="replace")
        effective_grade = args.grade
        if not effective_grade and file_path.suffix.lower() == ".json":
            try:
                parsed = json.loads(content)
                if isinstance(parsed, dict):
                    effective_grade = str(parsed.get("meta", {}).get("grade", "")).upper()
            except json.JSONDecodeError:
                pass
        all_issues.extend(lint_lines(file_path, content.splitlines(), effective_grade))
        all_issues.extend(check_structured_json(file_path, effective_grade))

    if all_issues:
        print(f"❌ 發現 {len(all_issues)} 項待修正問題：")
        for issue in all_issues:
            print(f"  - {issue}")
        return 1

    print(f"✅ 自動文字與結構質檢通過（共掃描 {len(files)} 個檔案）。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
