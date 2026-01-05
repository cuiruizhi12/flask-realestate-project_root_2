# ============================================================
# File: app/models/loan.py
# Description:
# - 금융(대출) 지원 정보 모델
# ============================================================

from app.db import db


class Loan(db.Model):
    __tablename__ = "loan_crawling"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(255))
    subject = db.Column(db.Text)

    loan_target = db.Column(db.Text)
    loan_rate = db.Column(db.String(100))
    loan_limit = db.Column(db.String(100))
    loan_period = db.Column(db.String(100))
