# ============================================================
# File: app/views/generative_ai/translate_views.py
# Description:
# - 생성형 AI 번역 페이지 View
# - 입력 언어(source_lang) / 출력 언어(target_lang) 처리
# - 번역 로직은 translation.py에 위임
# ============================================================ #

from flask import Blueprint, render_template, request
from app.ai.features.translation import translate_text

bp = Blueprint("translate", __name__, url_prefix="/ai/translate")


@bp.route("/", methods=["GET", "POST"])
def translate_page():
    # -------------------------
    # 기본값 설정
    # -------------------------
    prompt = ""
    result = ""
    source_lang = "ko"   # 기본 입력 언어: 한국어
    target_lang = "en"   # 기본 출력 언어: 영어

    # -------------------------
    # POST 요청 처리
    # -------------------------
    if request.method == "POST":
        prompt = request.form.get("prompt", "")
        source_lang = request.form.get("source_lang", "ko")
        target_lang = request.form.get("target_lang", "en")

        # 번역 함수 호출
        result = translate_text(
            text=prompt,
            source_lang=source_lang,
            target_lang=target_lang
        )

    # -------------------------
    # 템플릿 렌더링
    # -------------------------
    return render_template(
        "generative_ai/translation.html",
        prompt=prompt,
        result=result,
        source_lang=source_lang,
        target_lang=target_lang
    )
