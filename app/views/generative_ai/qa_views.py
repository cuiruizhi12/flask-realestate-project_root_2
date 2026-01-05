# ============================================================
# File: app/views/generative_ai/qa_views.py
# Description:
# - QA 기능 Blueprint
# ============================================================

from flask import Blueprint, request, jsonify, render_template

qa_bp = Blueprint(
    "qa",
    __name__,
    url_prefix="/qa"
)

# -----------------------------
# 1️⃣ QA 페이지 (GET)
# -----------------------------
@qa_bp.route("/", methods=["GET"])
def qa_page():
    return render_template("generative_ai/qa.html")

# -----------------------------
# 2️⃣ QA API (POST)
# -----------------------------
@qa_bp.route("/ask", methods=["POST"])
def ask_qa():
    context = request.json.get("context", "")
    question = request.json.get("question", "")

    answer = "QA 응답 예시입니다."

    return jsonify({"answer": answer})
