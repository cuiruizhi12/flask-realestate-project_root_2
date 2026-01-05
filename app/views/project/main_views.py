# ============================================================
# File: app/views/project/main_views.py
# Description: 메인 홈 화면 (대출 로직 제거 버전)
# ============================================================

from flask import Blueprint, render_template
from app.db import db
from app.models import Policy  # ✅ Loan 제거
from sqlalchemy import text
import random

bp = Blueprint("main", __name__, url_prefix="/")


@bp.route("/")
def index():
    # 임시 주석 (테이블 없어서 에러 방지)
    # policy_items = Policy.query.all()
    support_items = []  # 빈 리스트

    # house_items도 임시 주석 (real_estate 테이블 없음)
    # house_items = db.session.execute(
    #     text("""
    #         SELECT *
    #         FROM real_estate
    #         ORDER BY random()
    #         LIMIT 10
    #     """)
    # ).mappings().all()
    house_items = []

    return render_template(
        "project/main/main.html",
        policy_cards=support_items,
        house_cards=house_items
    )