# ============================================================
# File: app/views/generative_ai/keyword_writer_views.py
# Description: 키워드 기반 글쓰기 View
# ============================================================

from flask import Blueprint, render_template, request
from app.ai.features.keyword_writer import write_article_from_keywords

bp = Blueprint(
    "keyword_writer",
    __name__,
    url_prefix="/ai/keyword-writer"
)

@bp.route("/", methods=["GET", "POST"])
def keyword_writer_page():
    keywords = ""
    result = []

    if request.method == "POST":
        keywords = request.form.get("keywords", "")
        result = write_article_from_keywords(keywords)

    return render_template(
        "generative_ai/keyword_writer.html",
        keywords=keywords,
        result=result
    )

