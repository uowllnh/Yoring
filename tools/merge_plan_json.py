#!/usr/bin/env python3
"""통신사별 Firebase JSON의 SubscriptionPlan을 하나로 합친다."""

import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("-o", "--output", type=Path, default=Path("firebase-all-plans.json"))
    args = parser.parse_args()

    merged = {}
    for path in args.inputs:
        with path.open(encoding="utf-8") as source:
            plans = json.load(source).get("SubscriptionPlan", {})
        overlap = merged.keys() & plans.keys()
        if overlap:
            raise ValueError(f"{path}: 중복 키 {sorted(overlap)[:3]}")
        merged.update(plans)

    with args.output.open("w", encoding="utf-8") as output:
        json.dump({"SubscriptionPlan": merged}, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print(f"완료: {len(merged)}개 요금제 → {args.output}")


if __name__ == "__main__":
    main()
