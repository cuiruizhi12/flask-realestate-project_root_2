# ============================================================
# File: app/generative_ai/qa/service.py
# Description:
# - QA 전용 LLM 서비스
# ============================================================

from app.generative_ai.llm_client import call_llm_raw
from app.generative_ai.qa.prompt import QA_PROMPT


def call_qa_llm(context: str, question: str) -> str:
    prompt = QA_PROMPT.format(context=context, question=question)
    raw_text = call_llm_raw(prompt)

    # QA는 JSON이 아니라 텍스트 그대로 사용
    return raw_text.strip()
