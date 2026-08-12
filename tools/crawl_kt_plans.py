#!/usr/bin/env python3
"""KT 요금제 HTML 목록을 Yoring Realtime Database 형식으로 변환한다."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen


API_URL = "https://product.kt.com/wDic/getOptionItemListAjax.ajax"


class KtPlanParser(HTMLParser):
    """plan-list/detail-list의 실제 상품 행을 추출하는 최소 HTML 파서."""

    def __init__(self) -> None:
        super().__init__()
        self.table_class = ""
        self.table_depth = 0
        self.in_row = False
        self.cell_class = ""
        self.cell_depth = 0
        self.cell_text: list[str] = []
        self.row: dict[str, str] = {}
        self.rows: list[dict[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key: value or "" for key, value in attrs}
        if tag == "table":
            if not self.table_depth:
                classes = values.get("class", "").split()
                self.table_class = next(
                    (value for value in classes if value in ("plan-list", "detail-list")),
                    "",
                )
            self.table_depth += 1
        if self.table_class and tag == "tr":
            self.in_row = True
            self.row = {"table_class": self.table_class}
        if self.in_row and tag in ("th", "td"):
            self.cell_class = values.get("class", "").split()[0] if values.get("class") else tag
            self.cell_depth = 1
            self.cell_text = []
        elif self.cell_depth and tag not in {
            "area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr",
        }:
            self.cell_depth += 1
        if self.in_row and tag == "a":
            href = values.get("href", "")
            item_match = re.search(r"[?&]ItemCode=([^&]+)", href, re.I)
            if item_match:
                self.row["item_code"] = item_match.group(1)
            anchor_id = values.get("id", "")
            if anchor_id:
                self.row["product_code"] = anchor_id

    def handle_endtag(self, tag: str) -> None:
        if self.cell_depth:
            self.cell_depth -= 1
            if self.cell_depth == 0:
                text = " ".join("".join(self.cell_text).split())
                if text:
                    self.row[self.cell_class] = text
                self.cell_class = ""
        if tag == "tr" and self.in_row:
            if "title" in self.row and ("charge" in self.row or "info" in self.row):
                self.rows.append(self.row)
            self.in_row = False
        if tag == "table" and self.table_depth:
            self.table_depth -= 1
            if not self.table_depth:
                self.table_class = ""

    def handle_data(self, data: str) -> None:
        if self.cell_depth:
            self.cell_text.append(f" {data} ")


def fetch_page(page: int, page_size: int) -> str:
    query = urlencode(
        {
            "cate_code": "6002",
            "pageNo": page,
            "listSize": page_size,
            "filter_code": "191",
            "option_code": "260",
        }
    )
    request = Request(
        f"{API_URL}?{query}",
        headers={
            "Accept": "text/html, */*; q=0.01",
            "Referer": "https://product.kt.com/wDic/index.do?CateCode=6002&FilterCode=191",
            "User-Agent": "Mozilla/5.0 (compatible; YoringPlanCollector/1.0)",
            "X-Requested-With": "XMLHttpRequest",
        },
    )
    with urlopen(request, timeout=30) as response:
        return response.read().decode(response.headers.get_content_charset() or "utf-8")


def parse_rows(html: str) -> list[dict[str, str]]:
    parser = KtPlanParser()
    parser.feed(html)
    return parser.rows


def normalize_data(text: str) -> str:
    if re.search(r"데이터\s*(?:완전\s*)?무제한", text):
        return "무제한"
    match = re.search(r"데이터(?:\s*제공)?\s*([0-9,.]+)\s*(GB|MB)", text, re.I)
    if not match:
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


def extract_benefit(text: str, kind: str) -> str:
    if kind == "message":
        if re.search(r"문자\s*(?:기본\s*제공|무제한)", text):
            return "기본제공"
        match = re.search(r"문자\s*(?:최대\s*)?([0-9,]+)\s*건", text)
        return f"{match.group(1)}건" if match else ""
    if re.search(r"음성\s*기본\s*제공", text):
        return "기본제공"
    if re.search(r"(?:음성|집/이동전화)[^。]{0,30}무제한", text):
        return "무제한"
    match = re.search(r"(?:음성|통화)\s*(?:최대\s*)?([0-9,]+)\s*분", text)
    return f"{match.group(1)}분" if match else ""


def infer_network(name: str, text: str) -> str:
    combined = f"{name} {text}".upper()
    for network in ("5G", "LTE", "3G"):
        if network in combined:
            return network
    return ""


def normalize_row(row: dict[str, str]) -> tuple[str, dict[str, object]] | None:
    name = row.get("title", "").strip()
    info = row.get("info") or row.get("plan-info", "")
    price_match = re.search(r"([0-9][0-9,]*)", row.get("charge", ""))
    if not name or not price_match:
        return None
    price = int(price_match.group(1).replace(",", ""))
    code = row.get("product_code") or row.get("item_code")
    if not code:
        code = hashlib.sha1(name.encode("utf-8")).hexdigest()[:12]
    key = f"KT_{code}"
    value: dict[str, object] = {
        "sub_name": name,
        "telecom_name": "KT",
        "usage_network": infer_network(name, info),
        "data": normalize_data(info),
        "message": extract_benefit(info, "message"),
        "sale_price": "",
        "call": extract_benefit(info, "call"),
        "price": price,
    }
    speed = normalize_speed(info)
    if speed is not None:
        value["speed_limit"] = speed
    return key, value


def collect(page_size: int, delay: float, max_pages: int) -> dict[str, dict[str, object]]:
    plans: dict[str, dict[str, object]] = {}
    for page in range(1, max_pages + 1):
        rows = parse_rows(fetch_page(page, page_size))
        plan_rows = [row for row in rows if row["table_class"] == "plan-list"]
        if not plan_rows:
            break
        # 세부 행과 단일 대표 행을 모두 정규화하고, 상품코드/이름 중복은 제거한다.
        for row in rows:
            normalized = normalize_row(row)
            if normalized:
                key, value = normalized
                plans[key] = value
        print(f"수집 중: {page}페이지, 누적 {len(plans)}개", file=sys.stderr)
        if delay:
            time.sleep(delay)
    else:
        raise RuntimeError(f"{max_pages}페이지 안에 마지막 페이지를 찾지 못했습니다")
    return plans


def main() -> int:
    parser = argparse.ArgumentParser(description="KT 요금제를 Firebase 형식으로 수집합니다.")
    parser.add_argument("-o", "--output", type=Path, default=Path("firebase-kt-plans.json"))
    parser.add_argument("--page-size", type=int, default=10)
    parser.add_argument("--delay", type=float, default=0.2)
    parser.add_argument("--max-pages", type=int, default=100)
    args = parser.parse_args()
    plans = collect(args.page_size, args.delay, args.max_pages)
    result = {"SubscriptionPlan": plans}
    with args.output.open("w", encoding="utf-8") as output:
        json.dump(result, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print(f"완료: {len(plans)}개 요금제 → {args.output}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, ValueError) as error:
        print(f"오류: {error}", file=sys.stderr)
        raise SystemExit(1)
