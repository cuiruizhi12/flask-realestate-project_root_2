
# app/generative_ai/google_trends.py

import time
import random
from pytrends.request import TrendReq
import pandas as pd

# -------------------------
# 🔥 Anti-Bot 헤더 목록
# -------------------------
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.1 Safari/605.1.15",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:94.0) Gecko/20100101 Firefox/94.0",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0 Safari/537.36"
]


def get_headers():
    """랜덤 User-Agent로 헤더 생성"""
    return {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept-Language": "ko-KR,ko;q=0.9",
        "Referer": "https://trends.google.co.kr/trends/explore",
    }


# pytrends 객체 생성 (세션 전달 ❌ → 헤더만 전달 ✔)
pytrends = TrendReq(
    hl="ko",
    tz=540,
    requests_args={
        "headers": get_headers()
    }
)

# -------------------------
# 🔥 Anti-Bot safe payload loader
# -------------------------
def safe_build_payload(keyword, timeframe="today 12-m", geo="KR"):
    """429 방지를 위한 payload 호출"""
    for attempt in range(5):
        try:
            # 랜덤 딜레이 (사람 행동처럼)
            time.sleep(random.uniform(4, 12))

            # 매 요청마다 User-Agent 갱신 → 고정 UA는 차단당함
            pytrends.requests_args["headers"] = get_headers()

            pytrends.build_payload([keyword], timeframe=timeframe, geo=geo)
            return True

        except Exception as e:
            print(f"[WARN] Payload 실패 ({attempt+1}/5): {e}")
            time.sleep(random.uniform(15, 30))  # 실패 시 긴 대기

    return False


# -------------------------
# 기능별 함수
# -------------------------
def extract_keyword(text):
    words = text.replace(",", " ").replace(".", " ").split()
    words = [w for w in words if len(w) > 1]
    return words[0] if words else None


def get_related_keywords(keyword, timeframe="today 12-m", geo="KR"):
    if not safe_build_payload(keyword, timeframe, geo):
        return []

    try:
        result = pytrends.related_queries()
        df = result[keyword]["top"]
        return df["query"].tolist()[:10]
    except:
        return []


def get_interest_over_time(keyword, timeframe="today 12-m", geo="KR"):
    if not safe_build_payload(keyword, timeframe, geo):
        return []

    try:
        df = pytrends.interest_over_time()
        if df.empty:
            return []
        df = df.reset_index()
        return df.to_dict(orient="records")
    except:
        return []


def get_interest_by_region(keyword, geo="KR", resolution="REGION"):
    if not safe_build_payload(keyword, geo=geo):
        return []

    try:
        df = pytrends.interest_by_region(resolution=resolution)
        if df.empty:
            return []
        df = df.sort_values(keyword, ascending=False)
        return df.head(10).reset_index().to_dict("records")
    except:
        return []
