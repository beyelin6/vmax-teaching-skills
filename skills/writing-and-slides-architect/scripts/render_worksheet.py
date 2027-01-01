#!/usr/bin/env python3
"""Render A4 thinking-scaffold worksheet (HTML + print-ready PDF) with >=12pt lock.

Supports two modes defined in writing-and-slides-architect:
  - color (default): soft pastel blocks + optional header illustration
  - bw (optional): pure #FFFFFF background, crisp black borders, photocopy-safe
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import mimetypes
import shutil
import subprocess
import sys
from pathlib import Path

BROWSER_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "google-chrome",
    "chromium",
    "msedge",
]


def find_browser() -> str | None:
    """Locate a Chromium-based browser for headless HTML-to-PDF printing."""
    for candidate in BROWSER_CANDIDATES:
        path = Path(candidate)
        if path.is_file():
            return str(path)
        resolved = shutil.which(candidate)
        if resolved:
            return resolved
    return None


def encode_image_data_uri(image_path: Path | None) -> str:
    """Encode an optional decorative illustration into an inline data URI."""
    if not image_path or not image_path.is_file():
        return ""
    mime, _ = mimetypes.guess_type(image_path.name)
    mime = mime or "image/png"
    b64 = base64.b64encode(image_path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def build_css(mode: str) -> str:
    """Return A4 CSS enforcing >=12pt readable typography and color/bw theme."""
    is_bw = mode == "bw"
    page_bg = "#FFFFFF"
    header_bg = "#FFFFFF" if is_bw else "#FFF6E5"
    card_bg = "#FFFFFF" if is_bw else "#FFFDF9"
    accent_bg = "#FFFFFF" if is_bw else "#EEF6FF"
    bank_bg = "#FFFFFF" if is_bw else "#F3FAF4"
    border_col = "#000000" if is_bw else "#5B7B9A"
    title_col = "#000000" if is_bw else "#1F3A52"
    badge_bg = "#FFFFFF" if is_bw else "#2B5B84"
    badge_fg = "#000000" if is_bw else "#FFFFFF"
    badge_border = "1.5px solid #000000" if is_bw else "none"

    bw_filter = "filter: grayscale(100%);" if is_bw else ""

    return f"""
@page {{
  size: A4 portrait;
  margin: 8.5mm 10mm;
}}
* {{
  box-sizing: border-box;
}}
body {{
  margin: 0;
  padding: 0;
  background: {page_bg};
  color: #111111;
  font-family: "Noto Sans TC", "Microsoft JhengHei", "PingFang TC", sans-serif;
  font-size: 12pt;
  line-height: 1.4;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
  {bw_filter}
}}
.sheet {{
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 6px;
}}
.header {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: {header_bg};
  border: 1.8px solid {border_col};
  border-radius: 8px;
  padding: 8px 12px;
  gap: 10px;
}}
.header-main h1 {{
  margin: 0 0 3px 0;
  font-size: 16.5pt;
  color: {title_col};
}}
.subtitle {{
  margin: 0;
  font-size: 12pt;
}}
.student-info {{
  margin-top: 5px;
  font-size: 12pt;
  font-weight: 600;
}}
.illus {{
  max-height: 58px;
  max-width: 96px;
  object-fit: contain;
  border-radius: 6px;
}}
.section {{
  background: {card_bg};
  border: 1.5px solid {border_col};
  border-radius: 8px;
  padding: 7px 10px;
  break-inside: avoid;
}}
.section-accent {{
  background: {accent_bg};
}}
.section-bank {{
  background: {bank_bg};
}}
.sec-title {{
  display: inline-block;
  margin: 0 0 5px 0;
  padding: 1px 8px;
  font-size: 12.5pt;
  font-weight: 700;
  background: {badge_bg};
  color: {badge_fg};
  border: {badge_border};
  border-radius: 5px;
}}
.selection-row {{
  display: flex;
  flex-wrap: wrap;
  gap: 8px 14px;
  font-size: 12pt;
}}
.grid-2 {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 7px;
}}
.box {{
  border: 1.2px dashed {border_col};
  border-radius: 6px;
  padding: 6px 8px;
  min-height: 62px;
  background: #FFFFFF;
  font-size: 12pt;
}}
.box-title {{
  font-weight: 700;
  margin-bottom: 2px;
  font-size: 12pt;
  color: {title_col};
}}
.write-space {{
  height: 22px;
  border-bottom: 1px dotted {border_col};
  margin-top: 4px;
}}
.starters {{
  margin: 0;
  padding-left: 20px;
  font-size: 12pt;
}}
.starters li {{
  margin-bottom: 3px;
}}
.word-bank {{
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}}
.word-chip {{
  border: 1.2px solid {border_col};
  border-radius: 14px;
  padding: 1px 9px;
  font-size: 12pt;
  background: #FFFFFF;
}}
.checklist {{
  list-style: none;
  margin: 0;
  padding: 0;
  font-size: 12pt;
}}
.checklist li {{
  margin-bottom: 2px;
}}
"""


def render_html(data: dict, mode: str, illus_uri: str) -> str:
    """Assemble full A4 HTML document from lesson_pack JSON."""
    meta = data.get("meta", {})
    ws = data.get("worksheet", {})
    topic = html.escape(meta.get("topic", "未命名題目"))
    grade = html.escape(meta.get("grade", ""))
    subtitle = html.escape(
        ws.get("subtitle", "電腦引導用構思鷹架（請填寫關鍵詞，正式作文寫於稿紙）")
    )

    selections = "".join(
        f"<span>{html.escape(item)}</span>" for item in ws.get("selection_prompts", [])
    )
    pacing_cards = "".join(
        f'<div class="box"><div class="box-title">{html.escape(b.get("stage", ""))}</div>'
        f'<div>{html.escape(b.get("guide", ""))}</div><div class="write-space"></div></div>'
        for b in ws.get("pacing_blocks", [])
    )
    sensory_cards = "".join(
        f'<div class="box"><div class="box-title">{html.escape(s)}</div>'
        f'<div class="write-space"></div></div>'
        for s in ws.get("sensory_boxes", [])
    )
    starters = "".join(
        f"<li>{html.escape(st)}</li>" for st in ws.get("sentence_starters", [])
    )
    words = "".join(
        f'<span class="word-chip">□ {html.escape(w)}</span>'
        for w in ws.get("word_bank", [])
    )
    checks = "".join(
        f"<li>□ {html.escape(c)}</li>" for c in ws.get("checklist", [])
    )
    illus_tag = f'<img class="illus" src="{illus_uri}" alt="主題插圖">' if illus_uri else ""

    return f"""<!DOCTYPE html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<title>《{topic}》A4構思學習單 ({grade})</title>
<style>{build_css(mode)}</style>
</head>
<body>
<div class="sheet">
  <div class="header">
    <div class="header-main">
      <h1>《{topic}》寫作構思地圖（{grade}）</h1>
      <p class="subtitle">{subtitle}</p>
      <div class="student-info">班級：＿＿＿＿　座號：＿＿＿　姓名：＿＿＿＿＿＿</div>
    </div>
    {illus_tag}
  </div>

  <div class="section section-accent">
    <div class="sec-title">1. 審題選材定位</div>
    <div class="selection-row">{selections}</div>
  </div>

  <div class="section">
    <div class="sec-title">2. 段落結構與字數配速（只寫關鍵詞，不寫整篇作文）</div>
    <div class="grid-2">{pacing_cards}</div>
  </div>

  <div class="section">
    <div class="sec-title">3. 五感與動作線索採集盒</div>
    <div class="grid-2">{sensory_cards}</div>
  </div>

  <div class="section section-bank">
    <div class="sec-title">4. 句型起頭與語詞裝備庫（勾選想用的詞句）</div>
    <ul class="starters">{starters}</ul>
    <div class="word-bank" style="margin-top:5px;">{words}</div>
  </div>

  <div class="section">
    <div class="sec-title">5. 動筆完稿五步自我檢核</div>
    <ul class="checklist">{checks}</ul>
  </div>
</div>
</body>
</html>
"""


def print_html_to_pdf(browser: str, html_path: Path, pdf_path: Path) -> bool:
    """Use headless Chrome/Edge to print the A4 HTML into a vector PDF."""
    cmd = [
        browser,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path.resolve()}",
        html_path.resolve().as_uri(),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return result.returncode == 0 and pdf_path.is_file()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render A4 thinking-scaffold worksheet to HTML and PDF."
    )
    parser.add_argument("input_json", type=Path, help="Path to lesson_pack JSON")
    parser.add_argument(
        "--mode",
        choices=["color", "bw"],
        default="",
        help="Worksheet mode: color (default) or bw (#FFFFFF photocopy line-art)",
    )
    parser.add_argument(
        "--illustration",
        type=Path,
        default=None,
        help="Optional header illustration PNG/JPG",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Output folder (defaults to <input_json parent>/teacher_docs)",
    )
    args = parser.parse_args()

    if not args.input_json.exists():
        print(f"錯誤：找不到輸入檔 {args.input_json}", file=sys.stderr)
        return 2

    data = json.loads(args.input_json.read_text(encoding="utf-8-sig"))
    meta = data.get("meta", {})
    topic = meta.get("topic", "未命名題目")
    grade = meta.get("grade", "G4")
    mode = args.mode or meta.get("worksheet_mode", "color")
    mode_label = "黑白線稿" if mode == "bw" else "彩色圖解"

    out_dir = args.out_dir or (args.input_json.parent / "teacher_docs")
    out_dir.mkdir(parents=True, exist_ok=True)

    base_name = f"【A4構思學習單】《{topic}》{mode_label} ({grade})"
    html_path = out_dir / f"{base_name}.html"
    pdf_path = out_dir / f"{base_name}.pdf"

    illus_uri = encode_image_data_uri(args.illustration)
    html_content = render_html(data, mode, illus_uri)
    html_path.write_text(html_content, encoding="utf-8")
    print(f"  📝 已產出 A4 HTML（>=12pt 安全鎖）：{html_path.name}")

    browser = find_browser()
    if browser and print_html_to_pdf(browser, html_path, pdf_path):
        print(f"  🖨️ 已產出可列印 A4 PDF：{pdf_path.name}")
    else:
        print("  ℹ️ 未偵測到瀏覽器列印環境，已保留可列印 A4 HTML 供開啟列印。")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
