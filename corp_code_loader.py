"""
OpenDART 고유번호(corp_code) 로더
종목코드(stock_code) → corp_code 매핑을 위해
OpenDART에서 제공하는 기업 고유번호 파일을 다운로드/파싱합니다.
"""

import io
import os
import pickle
import xml.etree.ElementTree as ET
import zipfile

import requests


CORP_CODE_URL = "https://opendart.fss.or.kr/api/corpCode.xml"
CACHE_FILE = "corp_codes.pkl"


def download_corp_codes(api_key: str) -> dict:
    """OpenDART에서 기업 고유번호 파일을 다운로드하고 파싱합니다."""
    print("[*] 기업 고유번호 파일 다운로드 중...")
    resp = requests.get(CORP_CODE_URL, params={"crtfc_key": api_key}, timeout=30)
    resp.raise_for_status()

    mapping = {}
    with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
        for name in zf.namelist():
            if name.endswith(".xml"):
                with zf.open(name) as f:
                    tree = ET.parse(f)
                    root = tree.getroot()
                    for corp in root.findall("list"):
                        corp_code = corp.findtext("corp_code", "").strip()
                        corp_name = corp.findtext("corp_name", "").strip()
                        stock_code = corp.findtext("stock_code", "").strip()
                        if stock_code:  # 상장 기업만
                            mapping[stock_code] = {
                                "corp_code": corp_code,
                                "corp_name": corp_name,
                                "stock_code": stock_code,
                            }
    print(f"[*] 상장 기업 {len(mapping)}개 로드 완료")
    return mapping


def load_corp_codes(api_key: str) -> dict:
    """캐시가 있으면 캐시에서, 없으면 다운로드해서 반환합니다."""
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, "rb") as f:
            mapping = pickle.load(f)
        print(f"[*] 캐시에서 기업 고유번호 {len(mapping)}개 로드")
        return mapping

    mapping = download_corp_codes(api_key)
    with open(CACHE_FILE, "wb") as f:
        pickle.dump(mapping, f)
    return mapping


def get_corp_code(mapping: dict, stock_code: str):
    """종목코드로 corp_code를 조회합니다."""
    info = mapping.get(stock_code)
    return info["corp_code"] if info else None
