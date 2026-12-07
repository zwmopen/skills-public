"""Regression tests for the 2026-12-07 Tonglu editorial feedback.
Run: python -m unittest discover -s scripts -p test_qa_filler_v2.py
"""
import unittest
from qa_publish_text import check, hard_filler_errors


class FillerV2Tests(unittest.TestCase):
    def test_tonglu_rejected_excerpt(self):
        text = """桐庐冬日民宿聚会时间表♨️
🕒 单日参考时间轴（钟点为建议，可调整）
每段体验之间留出休息时间。
烧烤时生熟餐盘分开，再换上干爽衣物。
冬季日落后温差明显，烧烤区域的防风条件、用火规则，以及泡池开放情况，都值得出发前核实。
配图为AI场景示意，不代表实际房源设施。"""
        result = check(text)
        self.assertFalse(result["accepted"])
        record = result["versions"][0]
        for code in ("FAIL_REDUNDANT_EXPLANATION", "FAIL_COMMON_SENSE_FILLER",
                     "FAIL_GENERIC_DISCLAIMER", "FAIL_GENERIC_RISK_WARNING"):
            self.assertTrue(any(e.startswith(code) for e in record["errors"]), code)
        self.assertTrue(any(w.startswith("REVIEW_AI_DISCLOSURE") for w in record["warnings"]))

    def test_single_hit_fails(self):
        for text in ("单日参考时间轴（钟点为建议，可调整）",
                     "烧烤时生熟餐盘分开",
                     "具体设施、泡汤及户外活动以场地实际开放情况为准",
                     "泡池开放情况值得出发前核实",
                     "根据原素材"):
            with self.subTest(text=text):
                self.assertFalse(check(text)["accepted"])

    def test_keep_useful_and_required_information(self):
        text = """桐庐冬日团建
一日参考行程
12:00｜当地午餐
14:00｜室内桌游
饮酒后不要泡汤。
如场地禁止明火，改用室内电烤炉。
配图为AI场景示意，不代表实际房源设施。"""
        self.assertEqual(hard_filler_errors(text), [])
        result = check(text)
        self.assertTrue(result["accepted"])
        self.assertTrue(any(w.startswith("REVIEW_AI_DISCLOSURE")
                            for w in result["versions"][0]["warnings"]))


if __name__ == "__main__":
    unittest.main()
