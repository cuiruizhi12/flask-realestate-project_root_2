# ============================================================
# File: app/views/generative_ai/ner_views.py
# Description: 개체명 인식 View
# ============================================================

from flask import Blueprint, render_template, request
from app.ai.features.ner import extract_entities


bp = Blueprint(
    "ner",
    __name__,
    url_prefix="/ai/ner"
)

@bp.route("/", methods=["GET", "POST"])
def ner_page():
    prompt = ""
    entities = []

    if request.method == "POST":
        prompt = request.form.get("prompt", "")
        raw_result = extract_entities(prompt)

        # 🔹 entity 코드 → 한글 의미 매핑
        entity_map = {
            "PER": "사람",
            "LOC": "장소",
            "ORG": "조직",
            "B": "개체",
            "I": "개체"
        }

        # 🔹 화면용으로 결과 정리
        for item in raw_result:
            entities.append({
                "word": item["word"],
                "type": entity_map.get(item["entity"], "기타")
            })

    return render_template(
        "generative_ai/ner.html",
        prompt=prompt,
        entities=entities
    )
