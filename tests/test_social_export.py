import json
import unittest
from pathlib import Path

from scripts.social_export import check, student, visual


class Social(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((Path(__file__).parent/"fixtures/social-trace.json").read_text(encoding="utf8"))

    def test_cross_product(self):
        self.assertEqual(check(**self.data), "TRACE_ONLY")

    def test_no_page_cap(self):
        data = self.data
        for i in range(2, 22):
            doc = data["script"]
            doc["slides"].append(dict(slide_id=str(i)))
            doc["social"].append(dict(doc["social"][0], page_id=str(i)))
            lines = data["outputs"][0]["social"]
            lines.append(dict(lines[0], item_id=str(i)))
        check(**data)

    def test_negative(self):
        d = self.data
        for obj,key,val in [(d["script"],"version","old"),
                            (d["selection"]["selections"][0],"decision","HOLD"),
                            (d["source"]["social"][0],"source_page","10"),
                            (d["source"]["social"][0],"source_kind","待驗"),
                            (d["outputs"][0],"lesson_id","another"),
                            (d["outputs"][0]["social"][0],"coverage","pending")]:
            old = obj[key]
            obj[key] = val
            with self.assertRaises(ValueError):
                check(**d)
            obj[key] = old
        d["outputs"][0]["social"].pop()
        with self.assertRaises(ValueError):
            check(**d)

    def test_qa(self):
        for kind,keys in [("地圖","地名 方向 相對位置 比例 圖例 來源 示意"),
                          ("歷史","年代 地點 族群 物件 史料 創作區分")]:
            flags = dict.fromkeys((keys+" 可讀 美感 圖文關聯 原生構圖 繁中").split(),True)
            visual(kind, flags)
            for k in flags:
                with self.assertRaises(ValueError):
                    visual(kind, {**flags,k:False})
        with self.assertRaises(ValueError):
            student("方向為東","方向為東",["東"])
        self.assertEqual(student("觀察方向","觀察方向",["東"]), "觀察方向")

    def test_worksheet_without_script(self):
        data = self.data
        data.pop("script")
        data["requested"] = ["worksheet"]
        output = data["outputs"][0]
        output["social"] = [output["social"][1]]
        output.pop("slide_script_version")
        check(**data)
        output["social"][0].update(coverage="exempt", teacher_event="t1")
        with self.assertRaises(ValueError):
            check(**data)
        check(**data, verified_exemptions={"worksheet":{"k1":["t1"]}})

    def test_strategy_counts(self):
        p = Path(__file__).parents[1]/"skills/vmax-social-teaching/references/inquiry.md"
        lines = p.read_text(encoding="utf8").splitlines()
        for n in (9,28):
            line = next(s for s in lines if s.startswith(str(n)+" 大"))
            self.assertEqual(len(line.partition("：")[2].split("、")), n)
