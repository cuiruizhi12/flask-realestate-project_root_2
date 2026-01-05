# ============================================================
# File Path: app/ml_model/feature_schema.py
# Description:
# - 모델 학습 시 사용한 피처 스키마
# - 전세 / 월세(보증금, 월세) 공통
# ============================================================

COMMON_FEATURES = [
    "area_m2",
    "floor",
    "build_year",
    "year",
    "quarter",
    "gu_encoded",
]

JEONSE_FEATURES = COMMON_FEATURES
WOLSE_FEATURES  = COMMON_FEATURES
