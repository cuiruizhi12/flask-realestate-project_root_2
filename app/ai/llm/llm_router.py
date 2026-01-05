# ============================================================
# File: app/generative_ai/llm_router.py
# Description:
# - LLM 결과(JSON)를 기반으로 페이지 이동 정보 생성
# ============================================================

from urllib.parse import urlencode


def route_by_llm_result(result: dict) -> dict:
    """
    LLM 결과를 받아
    → redirect URL 또는 qa 응답 반환
    """

    intent = result.get("intent")

    # --------------------------------------------------------
    # 전월세 예측
    # --------------------------------------------------------
    if intent == "predict":
        params = {
            "rent_type": result.get("rent_type"),
            "max_deposit": result.get("max_deposit"),
            "max_monthly": result.get("max_monthly"),
            "move_in": result.get("move_in"),
            "region": result.get("region"),
        }

        # None 값 제거
        query = {k: v for k, v in params.items() if v is not None}

        return {
            "action": "redirect",
            "url": "/predict/search?" + urlencode(query)
        }

    # --------------------------------------------------------
    # 정책 추천
    # --------------------------------------------------------
    if intent == "policy":
        params = {
            "move_in": result.get("move_in"),
            "region": result.get("region"),
        }

        query = {k: v for k, v in params.items() if v is not None}

        return {
            "action": "redirect",
            "url": "/support/search?" + urlencode(query)
        }

    # --------------------------------------------------------
    # 일반 QA
    # --------------------------------------------------------
    return {
        "action": "qa",
        "data": result
    }
