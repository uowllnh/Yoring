#!/usr/bin/env python3
"""LG U+ 요금제를 Yoring Realtime Database 형식으로 변환한다."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen


API_URL = (
    "https://www.lguplus.com/uhdc/slit/display/v1/corner/"
    "PC_MobilePlanList_All?osType=ALL&channelType=PC&_error=false"
)


def fetch() -> dict[str, Any]:
    request = Request(
        API_URL,
        headers={
            "Accept": "application/json",
            "Referer": "https://www.lguplus.com/mobile/plan/mplan/plan-all",
            "User-Agent": "Mozilla/5.0 (compatible; YoringPlanCollector/1.0)",
            "X-Menu-Url": "/mobile/plan/mplan/plan-all",
            "X-User-Agent-Type": "PC",
        },
    )
    with urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get("statusCode") not in (None, 200, "200"):
        raise RuntimeError(f"LG U+ API 오류: {payload.get('message', payload)}")
    return payload


def detail_values(content: dict[str, Any]) -> dict[str, str]:
    values: dict[str, str] = {}
    for detail in content.get("contentDetails", []):
        kind = (detail.get("moduleKind") or {}).get("displayTypeId")
        if kind:
            values[kind] = str(detail.get("text") or "")
        if kind == "plan_name":
            values["link"] = str(detail.get("contentLinkUrl") or "")
    return values


def find_plan_contents(section: dict[str, Any]) -> list[dict[str, Any]]:
    plans: list[dict[str, Any]] = []
    for content in section.get("contents", []):
        values = detail_values(content)
        if values.get("plan_name"):
            plans.append(content)
        for detail in content.get("contentDetails", []):
            nested = detail.get("section")
            if nested:
                plans.extend(find_plan_contents(nested))
    return plans


def normalize_data(text: str) -> str:
    if "무제한" in text:
        return "무제한"
    match = re.search(r"([0-9,.]+)\s*(GB|MB)", text, re.I)
    if not match:
        return "0GB"
    value = float(match.group(1).replace(",", ""))
    if match.group(2).upper() == "MB":
        value /= 1000
    number = str(int(value)) if value.is_integer() else f"{value:.3f}".rstrip("0")
    return f"{number}GB"


def normalize_speed(text: str) -> float | None:
    match = re.search(r"([0-9.]+)\s*(K|M)bps", text, re.I)
    if not match:
        return None
    value = float(match.group(1))
    return value / 1000 if match.group(2).upper() == "K" else value


def allowance(text: str, label: str) -> str:
    if "기본제공" in text or "무제한" in text:
        return "기본제공"
    unit = "분" if label == "통화" else "건"
    match = re.search(rf"([0-9,]+)\s*{unit}", text)
    return f"{match.group(1)}{unit}" if match else ""


def infer_network(link: str, name: str) -> str:
    combined = f"{link} {name}".lower()
    if "5g" in combined:
        return "5G"
    if "lte" in combined:
        return "LTE"
    return ""


def normalize_content(content: dict[str, Any]) -> tuple[str, dict[str, object]]:
    values = detail_values(content)
    name = values["plan_name"].strip()
    price_match = re.search(r"([0-9][0-9,]*)", values.get("Price", ""))
    if not price_match:
        raise ValueError(f"{name}: 가격을 변환할 수 없습니다")
    data_text = values.get("Spec_desc1", "")
    speed_text = values.get("Spec_desc2", "")
    call_text = values.get("Spec_desc3", "")
    message_text = values.get("Spec_desc4", "")
    plan: dict[str, object] = {
        "sub_name": name,
        # 앱의 통신사 선택 값이 "LG"이므로 "LG U+"가 아닌 "LG"로 저장한다.
        "telecom_name": "LG",
        "usage_network": infer_network(values.get("link", ""), name),
        "data": normalize_data(data_text),
        "message": allowance(message_text, "문자"),
        "sale_price": "",
        "call": allowance(call_text, "통화"),
        "price": int(price_match.group(1).replace(",", "")),
    }
    speed = normalize_speed(speed_text)
    if speed is not None:
        plan["speed_limit"] = speed
    return f"LGU_{content['contentNo']}", plan


def build_firebase_data(payload: dict[str, Any]) -> dict[str, dict[str, object]]:
    plans: dict[str, dict[str, object]] = {}
    for section in payload.get("data", {}).get("sections", []):
        for content in find_plan_contents(section):
            key, value = normalize_content(content)
            plans[key] = value
    return {"SubscriptionPlan": plans}


def main() -> int:
    parser = argparse.ArgumentParser(description="LG U+ 요금제를 Firebase 형식으로 수집합니다.")
    parser.add_argument("-o", "--output", type=Path, default=Path("firebase-lgu-plans.json"))
    parser.add_argument("--input", type=Path, help="API 대신 저장된 원본 JSON 사용")
    args = parser.parse_args()
    if args.input:
        with args.input.open(encoding="utf-8") as source:
            payload = json.load(source)
    else:
        payload = fetch()
    result = build_firebase_data(payload)
    with args.output.open("w", encoding="utf-8") as output:
        json.dump(result, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print(f"완료: {len(result['SubscriptionPlan'])}개 요금제 → {args.output}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, ValueError, json.JSONDecodeError) as error:
        print(f"오류: {error}", file=sys.stderr)
        raise SystemExit(1)
