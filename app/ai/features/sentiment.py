# ============================================================
# File: app/generative_ai/sentiment.py
# Description:
# - 한국어 감정 분석
# - Hugging Face 공개 모델 사용
# - matthewburke/korean_sentiment
# ============================================================

from transformers import pipeline

# ------------------------------------------------------------
# 감정 분석 파이프라인 생성
# - text-classification task
# - ELECTRA 기반 한국어 감정 분석 모델
# - public 모델 → 토큰 필요 없음
# ------------------------------------------------------------
sentiment_analyzer = pipeline(
    task="text-classification",
    model="matthewburke/korean_sentiment"
)

def analyze_sentiment(text: str) -> dict:
    """
    입력된 한국어 문장의 감정을 분석한다.

    Args:
        text (str): 감정 분석할 문장

    Returns:
        dict:
            {
                "label": "positive" or "negative",
                "score": float
            }
    """

    # 1️⃣ 입력값 검사
    if not text or not text.strip():
        return {
            "label": "unknown",
            "score": 0.0
        }

    # 2️⃣ 모델 실행
    result = sentiment_analyzer(text)[0]

    # 3️⃣ 모델 라벨을 사람이 보기 좋게 변환
    #    (LABEL_1 → positive, LABEL_0 → negative)
    label_map = {
        "LABEL_1": "positive",
        "LABEL_0": "negative"
    }

    return {
        "label": label_map.get(result["label"], result["label"]),
        "score": round(result["score"], 4)
    }
