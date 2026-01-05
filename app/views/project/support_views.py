# ============================================================
# File: app/views/project/support_views.py
# Description:
# - 정책 조회 / 상세
# - policy_crawling 단일 테이블 사용
# - business_type prefix(앞글자) 기반 필터 적용
# ============================================================

from flask import Blueprint, render_template, request, url_for
from app.models import Policy
from sqlalchemy import or_

bp = Blueprint(
    "project_support",
    __name__,
    url_prefix="/support"
)

# ------------------------------------------------------------
# 목록 + 필터
# ------------------------------------------------------------
@bp.route("/search")
def support_search():
    """
    정책 조회 페이지
    - business_type: 주택공급 / 금융지원 / 기타 (앞글자 기준)
    - target_type  : 청년 / 신혼부부
    """

    # --------------------------------------------------------
    # 1. GET 파라미터 수집
    # --------------------------------------------------------
    business_types = request.args.getlist("business_type")
    target_types = request.args.getlist("target_type")

    # --------------------------------------------------------
    # 2. 기본 Query
    # --------------------------------------------------------
    query = Policy.query

    # --------------------------------------------------------
    # 3. business_type 필터 (🔥 핵심 수정)
    #    예) '주택공급 - 공공임대' → '주택공급%'
    # --------------------------------------------------------
    if business_types:
        business_conditions = []

        for bt in business_types:
            business_conditions.append(
                Policy.business_type.like(f"{bt}%")
            )

        query = query.filter(or_(*business_conditions))

    # --------------------------------------------------------
    # 4. target_type 필터 (정확 일치)
    # --------------------------------------------------------
    if target_types:
        query = query.filter(Policy.target_type.in_(target_types))

    # --------------------------------------------------------
    # 5. 조회
    # --------------------------------------------------------
    policies = query.order_by(Policy.id.desc()).all()

    # --------------------------------------------------------
    # 6. 화면용 데이터 가공
    # --------------------------------------------------------
    youth_items = []
    newlywed_items = []

    for policy in policies:
        item = {
            "id": policy.id,
            "title": policy.title,
            "subtitle": policy.support_details or "",
            "target_type": policy.target_type,
            "business_type": policy.business_type,
        }

        if policy.target_type == "청년":
            youth_items.append(item)
        elif policy.target_type == "신혼부부":
            newlywed_items.append(item)

    # --------------------------------------------------------
    # 7. 렌더링
    # --------------------------------------------------------
    return render_template(
        "project/support/support_search.html",
        youth_items=youth_items,
        newlywed_items=newlywed_items,
        selected_business=business_types,
        selected_target=target_types
    )


# ------------------------------------------------------------
# 상세
# ------------------------------------------------------------
@bp.route("/<int:pid>")
def detail_view(pid):
    """
    정책 상세 페이지
    """
    policy = Policy.query.get_or_404(pid)

    data = {
        "title": policy.title,
        "subtitle": policy.support_details,
        "summary": [
            {"label": "소득 기준", "value": policy.income_criteria},
            {"label": "자산 기준", "value": policy.asset_criteria},
            {"label": "연령 기준", "value": policy.age_criteria},
        ],
        "homepage_url": policy.homepage_url,
    }

    return render_template(
        "project/support/support_detail.html",
        data=data,
        return_url=url_for("project_support.support_search")
    )
