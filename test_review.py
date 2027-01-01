import unittest

from review import analyze


class FastAPIEvidenceTests(unittest.TestCase):
    def test_personal_contribution(self):
        cases = [
            ("用 FastAPI 开发了知识库问答接口。", "有相关项目经历"),
            ("项目后端使用 FastAPI，我负责 React 前端页面。", "证据不足"),
            ("熟悉 Python。", "证据不足"),
        ]
        for resume, expected in cases:
            with self.subTest(resume=resume):
                result, = analyze("能用 FastAPI 开发接口。", resume)
                self.assertEqual(result["status"], expected)
                self.assertEqual(result["evidence"], resume)
