import unittest

from crawl_lgu_plans import normalize_content, normalize_data, normalize_speed


class LguNormalizeTest(unittest.TestCase):
    def test_units(self):
        self.assertEqual("0.75GB", normalize_data("750MB"))
        self.assertEqual("무제한", normalize_data("무제한"))
        self.assertEqual(0.4, normalize_speed("+ 다 쓰면 최대 400Kbps"))

    def test_content_matches_app_model(self):
        content = {
            "contentNo": 1,
            "contentDetails": [
                {"moduleKind": {"displayTypeId": "plan_name"}, "text": "5G 테스트",
                 "contentLinkUrl": "/mobile/5g/test"},
                {"moduleKind": {"displayTypeId": "Spec_desc1"}, "text": "31GB"},
                {"moduleKind": {"displayTypeId": "Spec_desc2"}, "text": "최대 1Mbps"},
                {"moduleKind": {"displayTypeId": "Spec_desc3"}, "text": "음성통화 기본제공"},
                {"moduleKind": {"displayTypeId": "Spec_desc4"}, "text": "문자 기본제공"},
                {"moduleKind": {"displayTypeId": "Price"}, "text": "월 61,000원"},
            ],
        }
        key, plan = normalize_content(content)
        self.assertEqual("LGU_1", key)
        self.assertEqual("LG", plan["telecom_name"])
        self.assertEqual(61000, plan["price"])
        self.assertEqual("31GB", plan["data"])
        self.assertEqual(1.0, plan["speed_limit"])


if __name__ == "__main__":
    unittest.main()
