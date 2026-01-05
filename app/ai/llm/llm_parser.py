# ============================================================
# File: app/generative_ai/llm_parser.py
# Description:
# - LLM 응답(JSON 문자열)을 안전하게 dict로 변환
# ============================================================ #

import json


def parse_llm_json(raw_text: str) -> dict:
    """
    LLM이 반환한 JSON 문자열을 dict로 변환
    실패 시 기본 구조 반환
    """

    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:
        # 🔥 절대 서버 죽이지 않기
        return {
            "intent": "qa",
            "rent_type": "unknown",
            "max_deposit": None,
            "max_monthly": None,
            "move_in": None,
            "region": None
        }
