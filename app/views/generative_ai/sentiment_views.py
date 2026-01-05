# ============================================================
# File: app/views/generative_ai/sentiment_views.py
# Description: 감정 분석 View
# ============================================================

from flask import Blueprint, render_template, request
from app.ai.features.sentiment import analyze_sentiment

bp = Blueprint(
    "sentiment",
    __name__,
    url_prefix="/ai/sentiment"
)

@bp.route("/", methods=["GET", "POST"])
def sentiment_page():
    prompt = ""
    result = None

    if request.method == "POST":
        prompt = request.form.get("prompt", "")
        analysis = analyze_sentiment(prompt)

        # 🔹 영어 라벨 → 한글 변환
        label_map = {
            "positive": "긍정",
            "negative": "부정"
        }

        korean_label = label_map.get(
            analysis["label"],
            "알 수 없음"
        )

        # 🔹 사용자에게 보여줄 결과 가공
        result = {
            "label": korean_label,
            "score": analysis["score"]
        }

    return render_template(
        "generative_ai/sentiment.html",
        prompt=prompt,
        result=result
    )
