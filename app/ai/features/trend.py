# app/generative_ai/trend.py

from app.ai.llm.llm_client import call_llm


def summarize_trend(text: str) -> str:
    if not text or not text.strip():
        return "⚠️ 요약할 내용을 입력해 주세요."

    llm_prompt = f"""
너는 요약 시스템이다.
아래 내용을 요약하라.

규칙:
- 핵심만 요약
- 한 단락으로 출력
- 설명, 부연 금지

내용:
{text}
""".strip()

    return call_llm(llm_prompt)
