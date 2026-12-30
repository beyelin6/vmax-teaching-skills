"""Validate optional social projections. Never certify rendered files or grant approval."""
import json
import re
import sys
from pathlib import Path

import jsonschema


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rows(doc, name):
    path = Path(__file__).resolve().parents[1]/"core/schemas/vmax"/(name+".schema.json")
    schema = json.loads(path.read_text(encoding="utf8"))["properties"]["social"]
    jsonschema.Draft202012Validator(schema).validate(doc["social"])
    return doc["social"]


def check(source, selection, requested, outputs, script=None, verified_exemptions=None):
    require(requested and outputs, "缺少指定成品")
    docs = [selection, *outputs] + ([script] if script else [])
    require(all(d["lesson_id"] == source["lesson_id"] for d in docs), "跨課")
    require(selection["source_master_version"] == source["version"], "來源版本")
    facts = rows(source, "source-master")
    index = {f["knowledge_id"]: f for f in facts}
    require(len(index) == len(facts), "重複知識")
    evidence = {e["evidence_id"]: e for e in source["evidence_index"]}
    require(len(evidence) == len(source["evidence_index"]), "重複證據")
    for f in facts:
        ev = evidence.get(f["evidence_id"])
        require(ev and ev["source_ref"] == f["source_ref"] and
                f["source_page"] in {str(v) for v in (ev["printed_page"],ev["pdf_page"])
                                     if v is not None}, "證據頁碼")
        require((f["component"] == "延伸") == (f["source_kind"] != "教材事實")
                and f["source_kind"] != "待驗", "來源分層待查")
    require(selection["status"] == "LESSON_LOCKED" and
            selection["teacher_confirmation_status"] == "CONFIRMED", "未鎖定")
    choices = {c["candidate_id"]: c for c in selection["selections"]}
    require(len(choices) == len(selection["selections"]), "選用衝突")
    approved = set()
    for row in rows(selection, "approved-teaching-selection"):
        c = choices.get(row["approved_selection_ref"])
        key = row["knowledge_id"]
        require(key in index and c and c["confirmed_by_teacher"] is True
                and c["student_visible"] is True and c["decision"] in
                {"MUST_TEACH","OPTIONAL","EXTENSION"}, "未授權選用")
        if index[key]["component"] == "延伸":
            require(c.get("extension_student_approved") is True, "未授權延伸")
        approved.add(key)
    pages = set()
    if script:
        require(script["source_master_version"] == source["version"] and
                script["approved_selection_version"] == selection["version"], "稿本版本")
        slides = rows(script, "slide-script")
        require(len({(s["style_id"],s["anchor_sha256"]) for s in slides}) == 1, "視覺錨點")
        pages = {(s["knowledge_id"], s["page_id"]) for s in slides}
        require({p for _,p in pages} == {s["slide_id"] for s in script["slides"]}, "頁面不符")
        require(all(k in approved for k, _ in pages), "未選用")
    covered_pages = set()
    seen = set()
    core = {k for k,f in index.items() if f["source_kind"] == "教材事實"}
    for out in outputs:
        require(out["selection_version"] == selection["version"], "選用版本")
        for row in rows(out, "output-manifest"):
            product, key = row["product"], row["knowledge_id"]
            require(product in requested and key in index, "越界")
            require((product,key,row["item_id"]) not in seen, "重複覆蓋")
            seen.add((product,key,row["item_id"]))
            require(row["coverage"] != "pending", "待查")
            if row["coverage"] == "exempt":
                require(row["teacher_event"] in (verified_exemptions or {}).get(product, {}).get(key, []), "缺豁免")
                continue
            require(key in approved, "未選用")
            if product == "page":
                covered_pages.add((key,row["item_id"]))
                require(script and out["slide_script_version"] == script["version"]
                        and (key,row["item_id"]) in pages, "頁序或版本")
    require({p for p,_,_ in seen} == set(requested), "成品缺漏")
    for product in requested:
        require(core <= {k for p,k,_ in seen if p == product}, "課本缺漏")
    if "page" in requested:
        require(pages == covered_pages and pages, "逐頁缺漏")
    return "TRACE_ONLY"


def student(text, approved, answers):
    require(text == approved and text.strip() and not re.search(r"參考答案|解答|答案[：:]", text)
            and not any(a and a in text for a in answers), "核准文字或答案隔離")
    return text


def visual(kind, evidence):
    keys = {"地圖": "地名 方向 相對位置 比例 圖例 來源 示意",
            "歷史": "年代 地點 族群 物件 史料 創作區分",
            "圖表": "資料 單位 軸線", "一般": ""}[kind]
    for key in (keys+" 可讀 美感 圖文關聯 原生構圖 繁中").split():
        require(evidence.get(key) is True, key)


if __name__ == "__main__":
    print(check(**json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))))
