import unittest

from crawl_kt_plans import normalize_data, normalize_row, normalize_speed


class KtNormalizeTest(unittest.TestCase):
    def test_data_and_speed(self):
        self.assertEqual("0.75GB", normalize_data("데이터 750MB"))
        self.assertEqual("110GB", normalize_data("데이터 110GB 다 쓰면 최대 5Mbps"))
        self.assertEqual("무제한", normalize_data("데이터 무제한 25GB+속도제어"))
        self.assertEqual(0.4, normalize_speed("최대 400Kbps"))

    def test_row_matches_app_model(self):
        key, plan = normalize_row(
            {
                "table_class": "detail-list",
                "title": "5G 테스트",
                "info": "데이터 30GB 다 쓰면 최대 1Mbps 음성 무제한 문자 기본제공",
                "charge": "월 61,000원",
                "product_code": "TEST01",
            }
        )
        self.assertEqual("KT_TEST01", key)
        self.assertEqual(61000, plan["price"])
        self.assertEqual("30GB", plan["data"])
        self.assertEqual("KT", plan["telecom_name"])
        self.assertEqual(1.0, plan["speed_limit"])


if __name__ == "__main__":
    unittest.main()
