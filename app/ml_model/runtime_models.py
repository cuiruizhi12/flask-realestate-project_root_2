# ============================================================
# File Path: app/ml_model/runtime_models.py
# Description:
# - pkl 모델 로드 (실제 app/models 기준)
# ============================================================

import os
import joblib

# project_root_2/app
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

# project_root_2/app/models
MODEL_DIR = os.path.join(BASE_DIR, "models")

MODEL_PATHS = {
    "jeonse": os.path.join(MODEL_DIR, "model_jeonse.pkl"),
    "monthly_deposit": os.path.join(MODEL_DIR, "model_monthly_deposit.pkl"),
    "monthly_rent": os.path.join(MODEL_DIR, "model_monthly_rent.pkl"),
}

_MODEL_CACHE = {}

def get_model(model_key: str):
    if model_key not in MODEL_PATHS:
        raise ValueError(f"지원하지 않는 모델 타입: {model_key}")

    if model_key in _MODEL_CACHE:
        return _MODEL_CACHE[model_key]

    model_path = MODEL_PATHS[model_key]

    if not os.path.exists(model_path):
        raise FileNotFoundError(f"모델 파일 없음: {model_path}")

    model = joblib.load(model_path)
    _MODEL_CACHE[model_key] = model

    print(f"[MODEL LOADED] {model_key}: {model_path}")
    return model
