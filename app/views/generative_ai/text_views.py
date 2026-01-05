# app/views/generative_ai/text_views.py
# -------------------------------------------------------
# 텍스트 생성 페이지 View
# -------------------------------------------------------

from flask import Blueprint, render_template, request
from app.ai.features.text_generation import summarize_text as generate_text

bp = Blueprint("text", __name__, url_prefix="/ai/text")


@bp.route("/", methods=["GET", "POST"])
def text_page():
    prompt = ""
    result = ""

    if request.method == "POST":
        prompt = request.form.get("prompt", "")
        result = generate_text(prompt)

    return render_template(
        "generative_ai/text_generation.html",
        prompt=prompt,
        result=result
    )
