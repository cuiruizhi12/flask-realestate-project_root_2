# ============================================================
# File: app/models/policy.py
# Description:
# - 정책형 정부지원 정보 모델
# ============================================================

from app.db import db


class Policy(db.Model):
    __tablename__ = "policy_crawling"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(255))

    support_details = db.Column(db.Text)
    target_type = db.Column(db.String(100))
    business_type = db.Column(db.String(100))

    income_criteria = db.Column(db.String(255))
    asset_criteria = db.Column(db.String(255))
    age_criteria = db.Column(db.String(255))

    implementing_agency = db.Column(db.String(255))
    contact_department = db.Column(db.String(255))
    contact_number = db.Column(db.String(100))
    homepage_url = db.Column(db.Text)
