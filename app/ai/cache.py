# ============================================================
# File: app/generative_ai/cache.py
# Description:
# - 간단한 In-memory LLM 응답 캐시
# ============================================================

# 질문 → LLM 결과 저장
LLM_CACHE = {}

def get_cached_result(question: str):
    """
    캐시에서 결과 조회
    """
    return LLM_CACHE.get(question)


def set_cached_result(question: str, result: dict):
    """
    캐시에 결과 저장
    """
    LLM_CACHE[question] = result
