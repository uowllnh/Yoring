import unittest

from crawl_skt_plans import (
    build_firebase_data,
    normalize_data,
    normalize_plan,
    normalize_speed_limit,
)


class NormalizePlanTest(unittest.TestCase):
    def test_data_values_are_compatible_with_app_parser(self):
        self.assertEqual("무제한", normalize_data({"basOfrGbDataQtyCtt": "무제한"}))
        self.assertEqual("1.5GB", normalize_data({"basOfrGbDataQtyCtt": "1.5"}))
        self.assertEqual("0.5GB", normalize_data({"basOfrMbDataQtyCtt": "500"}))
        self.assertEqual("0GB", normalize_data({"basOfrMbDataQtyCtt": "함께쓰기"}))

    def test_speed_is_stored_in_mbps(self):
        self.assertEqual(0.4, normalize_speed_limit("최대 400kbps"))
        self.assertEqual(5.0, normalize_speed_limit("최대 5Mbps"))
        self.assertIsNone(normalize_speed_limit(""))

    def test_plan_has_java_model_fields_and_numeric_price(self):
        key, plan = normalize_plan(
            {
                "prodId": "NA1",
                "prodNm": "5G 테스트",
                "basFeeInfo": "69,000",
                "basOfrGbDataQtyCtt": "110",
                "basOfrCharCntCtt": "기본제공",
                "selAgrmtAplyMfixAmt": "51750",
                "basOfrVcallTmsCtt": "무제한",
                "qosDataQtyCtt": "최대 5Mbps",
            },
            "",
        )
        self.assertEqual("NA1", key)
        self.assertEqual(69000, plan["price"])
        self.assertEqual("110GB", plan["data"])
        self.assertEqual(5.0, plan["speed_limit"])
        self.assertEqual("5G", plan["usage_network"])

    def test_plan_with_non_numeric_price_is_excluded(self):
        result = build_firebase_data(
            [{"prodId": "NA2", "prodNm": "가격 문의", "basFeeInfo": "상세참조"}],
            "",
        )
        self.assertEqual({}, result["SubscriptionPlan"])


if __name__ == "__main__":
    unittest.main()
