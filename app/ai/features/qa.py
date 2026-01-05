# ============================================================
# File: app/generative_ai/qa.py
# Description:
# - 지문 기반 질의응답 (Extractive QA)
# ============================================================

from transformers import pipeline

qa_pipeline = pipeline(
    "question-answering",
    model="deepset/bert-base-cased-squad2"
)

def answer_question(context: str, question: str) -> str:
    # 1️⃣ 입력값 검사
    if not context or not question:
        return "⚠️ 지문과 질문을 모두 입력해 주세요."

    # 2️⃣ QA 실행
    result = qa_pipeline(
        question=question,
        context=context
    )

    return result["answer"]
