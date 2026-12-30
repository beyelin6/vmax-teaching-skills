import unittest
from scripts.social_export import render


class Export(unittest.TestCase):
    def setUp(self):
        self.page = dict(refs=["圖一"], mode="A", visual_checked=True, kind="地圖",
                         map_checked=True, concepts=3, approved=True,
                         student="你從圖中發現哪些變化？", teacher="教師專用")
        self.fact = dict(layer="教材原文", approved=True, source="測試第１頁", text="模擬資料")
        self.course = dict(grade=4, facts={"圖一": self.fact}, parts=[[self.page]])

    def test_student_only(self):
        result = render(self.course)
        self.assertIn(self.page["student"], result)
        self.assertNotIn("教師專用", result)
        self.assertNotIn("模擬資料", result)

    def test_reject(self):
        for change in [dict(mode="AB"), dict(concepts=4), dict(map_checked=False),
                       dict(student="答案：一"), dict(student="Prompt"),
                       dict(refs=[]), dict(approved=False), dict(visual_checked=False)]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                render(dict(self.course, parts=[[dict(self.page, **change)]]))
        with self.assertRaises(ValueError):
            render(dict(self.course, parts=[[self.page]*17]))
        self.fact["approved"] = False
        with self.assertRaises(ValueError):
            render(self.course)
