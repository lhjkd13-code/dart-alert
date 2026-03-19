#!/usr/bin/env python3
"""
DART 공시 알리미
관심 종목의 신규 공시를 주기적으로 확인하고 콘솔에 출력합니다.
"""

import json
import os
import sys
import time
from datetime import datetime, timedelta

import requests
import yaml
from dotenv import load_dotenv

from corp_code_loader import get_corp_code, load_corp_codes

load_dotenv()

DART_LIST_URL = "https://opendart.fss.or.kr/api/list.json"
SEEN_FILE = "seen_disclosures.json"


def load_config() -> dict:
    with open("config.yaml", "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_seen() -> set:
    if os.path.exists(SEEN_FILE):
        with open(SEEN_FILE, "r", encoding="utf-8") as f:
            return set(json.load(f))
    return set()


def save_seen(seen: set):
    with open(SEEN_FILE, "w", encoding="utf-8") as f:
        json.dump(list(seen), f)


def fetch_disclosures(api_key: str, corp_code: str, bgn_de: str, end_de: str) -> list:
    """OpenDART API로 공시 목록을 조회합니다."""
    params = {
        "crtfc_key": api_key,
        "corp_code": corp_code,
        "bgn_de": bgn_de,
        "end_de": end_de,
        "page_no": 1,
        "page_count": 100,
    }
    try:
        resp = requests.get(DART_LIST_URL, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as e:
        print(f"[!] API 요청 실패: {e}")
        return []

    if data.get("status") == "000":
        return data.get("list", [])
    elif data.get("status") == "013":
        # 조회된 데이터가 없음
        return []
    else:
        print(f"[!] API 오류: {data.get('status')} - {data.get('message')}")
        return []


def format_disclosure(item: dict) -> str:
    """공시 정보를 보기 좋게 포맷합니다."""
    corp_name = item.get("corp_name", "")
    report_nm = item.get("report_nm", "")
    rcept_no = item.get("rcept_no", "")
    rcept_dt = item.get("rcept_dt", "")
    flr_nm = item.get("flr_nm", "")  # 공시 제출인

    url = f"https://dart.fss.or.kr/dsaf001/main.do?rcept_no={rcept_no}"

    lines = [
        "=" * 60,
        f"  [{corp_name}] {report_nm}",
        f"  공시일: {rcept_dt}  |  제출인: {flr_nm}",
        f"  링크: {url}",
        "=" * 60,
    ]
    return "\n".join(lines)


def check_new_disclosures(
    api_key: str,
    corp_code_mapping: dict,
    watchlist: list,
    days_back: int,
    seen: set,
) -> list:
    """관심 종목의 새로운 공시를 확인합니다."""
    today = datetime.now()
    bgn_de = (today - timedelta(days=days_back)).strftime("%Y%m%d")
    end_de = today.strftime("%Y%m%d")

    new_items = []
    for stock in watchlist:
        stock_code = stock["code"]
        stock_name = stock.get("name", stock_code)
        corp_code = get_corp_code(corp_code_mapping, stock_code)

        if not corp_code:
            print(f"[!] 종목코드 {stock_code} ({stock_name})의 고유번호를 찾을 수 없습니다.")
            continue

        disclosures = fetch_disclosures(api_key, corp_code, bgn_de, end_de)
        for item in disclosures:
            rcept_no = item.get("rcept_no", "")
            if rcept_no and rcept_no not in seen:
                new_items.append(item)
                seen.add(rcept_no)

    return new_items


def main():
    config = load_config()
    api_key = os.getenv("DART_API_KEY")
    if not api_key:
        print("[!] DART_API_KEY가 설정되지 않았습니다. .env 파일을 확인하세요.")
        sys.exit(1)

    watchlist = config.get("watchlist", [])
    if not watchlist:
        print("[!] 관심 종목이 없습니다. config.yaml을 확인하세요.")
        sys.exit(1)

    check_interval = config.get("check_interval", 300)
    days_back = config.get("days_back", 1)

    print("=" * 60)
    print("  DART 공시 알리미 시작")
    print(f"  관심 종목: {', '.join(s.get('name', s['code']) for s in watchlist)}")
    print(f"  체크 주기: {check_interval}초")
    print("=" * 60)

    # 기업 고유번호 로드
    corp_code_mapping = load_corp_codes(api_key)

    # 이전에 본 공시 로드
    seen = load_seen()

    print(f"\n[*] 모니터링 시작... (Ctrl+C로 종료)\n")

    try:
        while True:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{now}] 공시 확인 중...")

            new_items = check_new_disclosures(
                api_key, corp_code_mapping, watchlist, days_back, seen
            )

            if new_items:
                print(f"\n[!] 새로운 공시 {len(new_items)}건 발견!\n")
                for item in new_items:
                    print(format_disclosure(item))
                save_seen(seen)
            else:
                print(f"[{now}] 새로운 공시 없음")

            time.sleep(check_interval)

    except KeyboardInterrupt:
        print("\n[*] 모니터링 종료")
        save_seen(seen)


if __name__ == "__main__":
    main()
