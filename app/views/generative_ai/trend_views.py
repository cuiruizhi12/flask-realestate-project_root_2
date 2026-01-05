# ============================================================
# File: app/views/generative_ai/trend_views.py
# Description: 트렌드 요약 페이지 (Generative AI 기능 중 하나)
# 중요: Blueprint 이름은 반드시 'bp'로 정의해야 __init__.py에서 import 가능!
# ============================================================

from flask import Blueprint, render_template, request

# app.ai.features.trend 에서 summarize_trend 함수 가져오기
# (너의 프로젝트 구조상 app/ai/features/trend.py 에 있을 가능성 높음)
from app.ai.features.trend import summarize_trend

# ← 여기서 반드시 변수명을 'bp'로 해야 __init__.py에서 import 성공!
bp = Blueprint(
    "trend",
    __name__,
    url_prefix="/ai/trend"
)


@bp.route("/", methods=["GET", "POST"])
def trend_page():
    prompt = ""
    result = ""

    if request.method == "POST":
        prompt = request.form.get("prompt", "").strip()

        if not prompt:
            result = "⚠️ 요약할 내용을 입력해 주세요."
        else:
            try:
                result = summarize_trend(prompt)
            except Exception as e:
                result = f"⚠️ 요약 중 오류가 발생했습니다: {str(e)}"

    return render_template(
        "generative_ai/trend.html",  # 템플릿 파일명 확인 필요 (보통 이렇게)
        prompt=prompt,
        result=result
    )