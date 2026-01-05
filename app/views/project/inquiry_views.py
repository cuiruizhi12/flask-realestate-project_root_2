# ===============================================
# File: app/views/inquiry_views.py
# Description:
# - 문의(Question/Answer) UI 확인용
# - 아직 DB 모델 연결하지 않음
# ===============================================

from flask import Blueprint, render_template, redirect, url_for

bp = Blueprint('inquiry', __name__, url_prefix='/inquiry')


# ===============================================
# 🔹 /inquiry → /list
# ===============================================
@bp.route('/')
def inquiry_main():
    return redirect(url_for('inquiry.inquiry_list'))


# ===============================================
# 🔹 문의 목록 (더미 데이터)
# ===============================================
@bp.route('/list')
def inquiry_list():
    dummy_questions = [
        {'id': 1, 'subject': '정부지원 문의', 'author': 'alice', 'create_date': '2025-11-08'},
        {'id': 2, 'subject': '검색 방법 문의', 'author': 'bob', 'create_date': '2025-11-07'},
        {'id': 3, 'subject': '로그인 문제', 'author': 'charlie', 'create_date': '2025-11-06'},
    ]

    return render_template(
        'inquiry/inquiry_list.html',
        question_list=dummy_questions
    )
