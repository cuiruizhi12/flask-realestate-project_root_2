# ============================================================
# File: app/generative_ai/ner.py
# Description:
# - 한국어 개체명 인식 (NER)
# ============================================================

from transformers import pipeline

ner_model = pipeline(
    "ner",
    model="monologg/koelectra-base-v3-naver-ner",
    aggregation_strategy="simple"
)

def extract_entities(text: str) -> list:
    # 1️⃣ 입력값 검사
    if not text or not text.strip():
        return []

    # 2️⃣ 개체명 인식 실행
    results = ner_model(text)

    entities = []
    for r in results:
        entities.append({
            "entity": r["entity_group"],
            "word": r["word"]
        })

    return entities
