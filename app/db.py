# ============================================================
# File: app/db.py
# Description:
# - SQLAlchemy 단일 인스턴스
# ============================================================

from flask_sqlalchemy import SQLAlchemy

# ⚠ 다른 파일에서 SQLAlchemy() 다시 만들면 안 됨
db = SQLAlchemy()
