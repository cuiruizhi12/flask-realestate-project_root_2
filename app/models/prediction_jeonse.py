# ============================================================
# File: app/models/prediction_jeonse.py
# Description:
# - 전세 예측 결과 테이블 모델
# - 지도 / API / 예측 페이지 공통 사용
# ============================================================

from app.db import db


class PredictionJeonse(db.Model):
    __tablename__ = "prediction_jeonse"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    gu = db.Column(db.String(50), nullable=False)
    year = db.Column(db.Integer, nullable=False)

    predicted = db.Column(db.Float, nullable=False)
    lower_bound = db.Column(db.Float, nullable=True)
    upper_bound = db.Column(db.Float, nullable=True)

    def __repr__(self):
        return f"<PredictionJeonse {self.gu} {self.year}>"
