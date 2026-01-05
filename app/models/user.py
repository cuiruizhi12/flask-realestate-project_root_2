# ============================================================
# File: app/models/user.py
# Description:
# - 사용자(회원) 정보 모델
# - 로그인 / 회원가입 공통 사용
# ============================================================

from app.db import db


class User(db.Model):
    __tablename__ = "users"

    # 기본 키
    id = db.Column(db.Integer, primary_key=True)

    # 로그인 정보
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

    # 생성일
    created_at = db.Column(
        db.DateTime,
        server_default=db.func.now()
    )

    def __repr__(self):
        return f"<User {self.username}>"
