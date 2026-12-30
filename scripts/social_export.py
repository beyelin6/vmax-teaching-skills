"""Offline export of reviewed, student-facing social studies pages."""
import json
import re
import sys
from pathlib import Path


def render(course):
    grade = course["grade"]
    if grade not in (3, 4, 5, 6):
        raise ValueError("年級")
    facts = course["facts"]
    output = []
    for part in course["parts"]:
        if not 1 <= len(part) <= 16:
            raise ValueError("頁數")
        pages = []
        for i, page in enumerate(part, 1):
            ids = page["refs"]
            if not ids or not all(isinstance(k, str) and k.strip() for k in ids):
                raise ValueError("缺少來源")
            for key in ids:
                fact = facts[key]
                if (fact["layer"] not in ("教材原文", "教師補充", "系統延伸")
                        or fact["approved"] is not True or not fact["source"].strip()
                        or not fact["text"].strip()):
                    raise ValueError("來源未核准")
            if page["mode"] not in ("A", "B") or page["visual_checked"] is not True:
                raise ValueError("視覺未確認")
            if page["kind"] not in ("一般", "地圖", "離堂"):
                raise ValueError("頁型")
            if page["kind"] == "地圖" and page.get("map_checked") is not True:
                raise ValueError("地圖未核對")
            count = page["concepts"]
            if type(count) is not int or count < 0 or (
                    page["kind"] != "離堂" and count > (3 if grade <= 4 else 4)):
                raise ValueError("概念數")
            text = page["student"]
            if (page["approved"] is not True or not text.strip()
                    or re.search(r"[A-Za-z]|參考答案|解答|答案[：:]|[<>]", text)):
                raise ValueError("學生稿待複核")
            pages.append(f"## 第 {i} 頁\n\n{text}\n\n© Bee老師 🐝 社會教室")
        output.append("\n\n".join(pages))
    if len(output) not in (1, 2):
        raise ValueError("部分數")
    return "\n\n---\n\n".join(output)


if __name__ == "__main__":
    print(render(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))))
