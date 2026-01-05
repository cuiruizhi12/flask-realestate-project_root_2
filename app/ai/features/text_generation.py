# ============================================================
# File: app/generative_ai/text_generation.py
# Description:
# - 한국어 문서 요약
# ============================================================

from transformers import pipeline

# KoBART 요약 모델
summarizer = pipeline(
    "summarization",
    model="gogamza/kobart-base-v2"
)

def summarize_text(text: str) -> str:
    # 1️⃣ 입력값 검사
    if not text or not text.strip():
        return "⚠️ 요약할 문장을 입력해 주세요."

    # 2️⃣ 요약 실행
    result = summarizer(
        text,
        max_length=120,
        min_length=30,
        do_sample=False
    )

    return result[0]["summary_text"]
