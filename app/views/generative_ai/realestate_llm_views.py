# app/views/generative_ai/realestate_llm_views.py
from flask import Blueprint, request, jsonify
from app.utils.llm_loader import ask_realestate_expert

bp = Blueprint("realestate_llm", __name__, url_prefix="/api/realestate")


@bp.route("/consult", methods=["POST"])
def consult():
    data = request.get_json() or {}
    question = data.get("question", "").strip()

    if not question:
        return jsonify({"error": "질문을 입력해주세요."}), 400

    try:
        answer = ask_realestate_expert(question)
        return jsonify({"answer": answer})
    except Exception as e:
        return jsonify({"error": "AI 응답 중 오류가 발생했습니다."}), 500