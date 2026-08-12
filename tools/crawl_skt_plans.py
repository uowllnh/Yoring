#!/usr/bin/env python3
"""T world 요금제를 Yoring Realtime Database 형식으로 변환한다."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import time
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen


API_URL = "https://www.tworld.co.kr/core-product/v1/product/mobile/plan-overall-list"
DEFAULT_CATEGORY = "F01100"
DEFAULT_PAGE_SIZE = 50


def fetch_page(category: str, page: int, size: int) -> dict[str, Any]:
    query = urlencode(
        {
            "idxCtgCd": category,
            "size": size,
            "page": page,
            "order": "recommend",
        }
    )
    request = Request(
        f"{API_URL}?{query}",
        headers={
            "Accept": "application/json",
            "Referer": "https://www.tworld.co.kr/web/product/plan/list",
            "User-Agent": "Mozilla/5.0 (compatible; YoringPlanCollector/1.0)",
        },
    )
    with urlopen(request, timeout=30) as response:
        payload = json.load(response)

    if payload.get("code") != "00":
        raise RuntimeError(f"T world API 오류: {payload.get('msg', payload)}")
    return payload["result"]


def collect_plans(category: str, page_size: int, delay: float) -> list[dict[str, Any]]:
    plans: list[dict[str, Any]] = []
    page = 1
    total_count: int | None = None

    while total_count is None or len(plans) < total_count:
        result = fetch_page(category, page, page_size)
        page_plans = result.get("mobilePlanList", [])
        total_count = int(result.get("totalCount", 0))
        if not page_plans:
            break
        plans.extend(page_plans)
        print(
            f"수집 중: {min(len(plans), total_count)}/{total_count}",
            file=sys.stderr,
        )
        page += 1
        if len(plans) < total_count and delay:
            time.sleep(delay)

    if total_count is not None and len(plans) < total_count:
        raise RuntimeError(f"수집 누락: 전체 {total_count}개 중 {len(plans)}개만 수집")
    return plans[:total_count]


def format_number(value: float) -> str:
    if math.isclose(value, round(value)):
        return str(round(value))
    return f"{value:.3f}".rstrip("0").rstrip(".")


def normalize_data(plan: dict[str, Any]) -> str:
    gb = str(plan.get("basOfrGbDataQtyCtt") or "").strip()
    mb = str(plan.get("basOfrMbDataQtyCtt") or "").strip()

    if gb == "무제한":
        return "무제한"
    if gb:
        try:
            return f"{format_number(float(gb.replace(',', '')))}GB"
        except ValueError:
            pass
    if mb:
        try:
            # 앱은 숫자를 모두 GB로 해석하므로 MB를 반드시 GB로 환산한다.
            return f"{format_number(float(mb.replace(',', '')) / 1000)}GB"
        except ValueError:
            pass
    return "0GB"


def normalize_speed_limit(raw_value: Any) -> float | None:
    text = str(raw_value or "").lower().replace(" ", "")
    match = re.search(r"(\d+(?:\.\d+)?)\s*(m|k)bps", text)
    if not match:
        return None
    value = float(match.group(1))
    return value / 1000 if match.group(2) == "k" else value


def infer_network(name: str, default_network: str) -> str:
    upper_name = name.upper()
    if "5G" in upper_name:
        return "5G"
    if "LTE" in upper_name:
        return "LTE"
    # 목록 API에는 망 구분 필드가 없으므로 이름으로 확인되지 않으면 사용자 지정값을 쓴다.
    return default_network


def normalize_plan(plan: dict[str, Any], default_network: str) -> tuple[str, dict[str, Any]]:
    product_id = str(plan.get("prodId") or "").strip()
    name = str(plan.get("prodNm") or "").strip()
    if not product_id or not name:
        raise ValueError(f"필수 필드가 없는 상품: {plan}")

    try:
        price = int(str(plan.get("basFeeInfo") or "0").replace(",", ""))
    except ValueError as error:
        raise ValueError(f"{product_id}의 가격을 변환할 수 없습니다") from error

    normalized: dict[str, Any] = {
        "sub_name": name,
        "telecom_name": "SKT",
        "usage_network": infer_network(name, default_network),
        "data": normalize_data(plan),
        "message": str(plan.get("basOfrCharCntCtt") or ""),
        "sale_price": str(plan.get("selAgrmtAplyMfixAmt") or ""),
        "call": str(plan.get("basOfrVcallTmsCtt") or ""),
        "price": price,
    }
    speed_limit = normalize_speed_limit(plan.get("qosDataQtyCtt"))
    if speed_limit is not None:
        normalized["speed_limit"] = speed_limit
    return product_id, normalized


def build_firebase_data(
    plans: list[dict[str, Any]], default_network: str
) -> dict[str, dict[str, dict[str, Any]]]:
    normalized: dict[str, dict[str, Any]] = {}
    for plan in plans:
        try:
            product_id, value = normalize_plan(plan, default_network)
        except ValueError as error:
            # "상세참조" 가격처럼 앱에서 숫자로 사용할 수 없는 상품은 제외한다.
            print(f"제외: {error}", file=sys.stderr)
            continue
        normalized[product_id] = value
    return {"SubscriptionPlan": normalized}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="SKT 요금제를 수집해 Firebase Realtime Database 가져오기 JSON을 생성합니다."
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("firebase-skt-plans.json"),
        help="출력 파일 (기본값: firebase-skt-plans.json)",
    )
    parser.add_argument("--category", default=DEFAULT_CATEGORY)
    parser.add_argument("--page-size", type=int, default=DEFAULT_PAGE_SIZE)
    parser.add_argument("--delay", type=float, default=0.2, help="페이지 요청 간 대기(초)")
    parser.add_argument(
        "--default-network",
        choices=("", "5G", "LTE"),
        default="",
        help="상품명에서 망을 판별할 수 없을 때 사용할 값",
    )
    parser.add_argument(
        "--input",
        type=Path,
        help="API 호출 대신 저장된 원본 응답 JSON을 사용",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.page_size < 1:
        raise ValueError("--page-size는 1 이상이어야 합니다")

    if args.input:
        with args.input.open(encoding="utf-8") as source:
            payload = json.load(source)
        plans = payload.get("result", payload).get("mobilePlanList", [])
    else:
        plans = collect_plans(args.category, args.page_size, args.delay)

    firebase_data = build_firebase_data(plans, args.default_network)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as output:
        json.dump(firebase_data, output, ensure_ascii=False, indent=2)
        output.write("\n")

    count = len(firebase_data["SubscriptionPlan"])
    print(f"완료: {count}개 요금제 → {args.output}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, ValueError, json.JSONDecodeError) as error:
        print(f"오류: {error}", file=sys.stderr)
        raise SystemExit(1)
