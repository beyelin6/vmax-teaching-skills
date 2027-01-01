#!/usr/bin/env python3
"""Package slide PNGs into high-res PNG ZIP and compressed JPEG PDF deliverables.

Creates the standard Bee老師作文教室 4-subfolder structure and converts each
deck folder into both a lossless PNG ZIP and a compressed (JPEG 85%) PDF.
"""

from __future__ import annotations

import argparse
import io
import re
import shutil
import sys
import zipfile
from pathlib import Path

from PIL import Image

SUBFOLDER_CLASSROOM = "01_課堂講解版（雙欄對照·投影用）"
SUBFOLDER_STUDENT = "02_學生探索版（iPad分軌·自學用）"
SUBFOLDER_TEACHER = "03_教師備課與學習單"
SUBFOLDER_ARCHIVE = "【封存舊版】"


def natural_sort_key(path: Path) -> list[int | str]:
    """Sort filenames naturally so slide_2 comes before slide_10."""
    parts = re.split(r"(\d+)", path.name)
    return [int(p) if p.isdigit() else p.lower() for p in parts]


def build_png_zip(png_files: list[Path], zip_path: Path) -> None:
    """Archive high-resolution PNG files into a ZIP file."""
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for png in png_files:
            zf.write(png, arcname=png.name)


def build_compressed_pdf(
    png_files: list[Path], pdf_path: Path, quality: int = 85
) -> None:
    """Convert PNG slides to JPEG-compressed pages and combine into one PDF."""
    jpeg_pages: list[Image.Image] = []
    buffers: list[io.BytesIO] = []
    try:
        for png in png_files:
            with Image.open(png) as img:
                rgb = img.convert("RGB")
                buf = io.BytesIO()
                rgb.save(buf, format="JPEG", quality=quality, optimize=True)
                buf.seek(0)
                buffers.append(buf)
                jpeg_pages.append(Image.open(buf))

        first, rest = jpeg_pages[0], jpeg_pages[1:]
        first.save(
            pdf_path,
            format="PDF",
            save_all=True,
            append_images=rest,
            resolution=150.0,
        )
    finally:
        for page in jpeg_pages:
            page.close()
        for buf in buffers:
            buf.close()


def package_deck(src_dir: Path, dest_dir: Path, base_name: str, quality: int) -> bool:
    """Package a folder of PNGs into <base_name>.zip and <base_name>.pdf."""
    if not src_dir.exists():
        return False
    pngs = sorted(src_dir.glob("*.png"), key=natural_sort_key)
    if not pngs:
        return False

    dest_dir.mkdir(parents=True, exist_ok=True)
    zip_path = dest_dir / f"{base_name}.zip"
    pdf_path = dest_dir / f"{base_name}.pdf"
    build_png_zip(pngs, zip_path)
    build_compressed_pdf(pngs, pdf_path, quality=quality)
    print(f"  📦 {base_name} ({len(pngs)} 頁) -> PNG ZIP + 壓縮 PDF")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Package writing-and-slides-architect PNGs into 4 subfolders."
    )
    parser.add_argument("input_dir", type=Path, help="Workspace folder with deck subfolders")
    parser.add_argument("--topic", required=True, help="Essay topic without brackets")
    parser.add_argument("--grade", required=True, help="Grade tag, e.g. G4")
    parser.add_argument("--theme", default="", help="Optional theme prefix")
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output root folder (defaults to <input_dir>/Bee老師作文教室)",
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=85,
        help="JPEG quality (82-88 recommended, default: 85)",
    )
    args = parser.parse_args()

    if not args.input_dir.exists():
        print(f"錯誤：找不到輸入資料夾 {args.input_dir}", file=sys.stderr)
        return 2

    out_root = args.out or (args.input_dir / "Bee老師作文教室")
    topic_dir = out_root / f"【作文】《{args.topic}》"
    d_classroom = topic_dir / SUBFOLDER_CLASSROOM
    d_student = topic_dir / SUBFOLDER_STUDENT
    d_teacher = topic_dir / SUBFOLDER_TEACHER
    d_archive = topic_dir / SUBFOLDER_ARCHIVE
    for folder in (d_classroom, d_student, d_teacher, d_archive):
        folder.mkdir(parents=True, exist_ok=True)

    prefix = f"[{args.theme}]" if args.theme else ""
    packaged = 0

    if package_deck(
        args.input_dir / "classroom",
        d_classroom,
        f"【課堂講解】{prefix}《{args.topic}》雙欄對照教學簡報 ({args.grade})",
        args.quality,
    ):
        packaged += 1

    for path_key in ("A", "B", "C"):
        for candidate in sorted(args.input_dir.glob(f"student_{path_key}*")):
            if candidate.is_dir():
                suffix = candidate.name.replace(f"student_{path_key}", "").lstrip("_-")
                path_label = f"路徑{path_key}-{suffix}" if suffix else f"路徑{path_key}"
                if package_deck(
                    candidate,
                    d_student,
                    f"【學生iPad】{prefix}《{args.topic}》自主探索簡報_{path_label} ({args.grade})",
                    args.quality,
                ):
                    packaged += 1

    if package_deck(
        args.input_dir / "teacher_overview",
        d_teacher,
        f"【教師用·全景導學】{args.topic}教學簡報 ({args.grade}·完整版)",
        args.quality,
    ):
        packaged += 1

    teacher_src = args.input_dir / "teacher_docs"
    if teacher_src.exists():
        for doc in sorted(teacher_src.iterdir()):
            if doc.is_file():
                shutil.copy2(doc, d_teacher / doc.name)
                print(f"  📄 教師備課與學習單 -> {doc.name}")

    print(f"✅ 打包完成：{topic_dir}（共產出 {packaged} 組簡報雙軌包）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
