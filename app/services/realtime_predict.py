# ============================================================
# File Path: app/services/realtime_predict.py
# Description:
# - 실시간 전월세 예측
# ============================================================

import os
import joblib
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "models")

MODEL_PATHS = {
    "jeonse": os.path.join(MODEL_DIR, "model_jeonse.pkl"),
    "monthly_deposit": os.path.join(MODEL_DIR, "model_monthly_deposit.pkl"),
    "monthly_rent": os.path.join(MODEL_DIR, "model_monthly_rent.pkl"),
}

GU_ENCODING = {
    "은평구": 0,
    "구로구": 1
}

_MODEL_CACHE = {}


def load_model(key):
    if key not in _MODEL_CACHE:
        _MODEL_CACHE[key] = joblib.load(MODEL_PATHS[key])
    return _MODEL_CACHE[key]


def predict_realtime(input_data: dict, model_key: str) -> float:
    model = load_model(model_key)

    yq = int(input_data["y_quarter"])
    year = yq // 10
    quarter = yq % 10

    X = pd.DataFrame([{
        "area_m2": input_data["area_m2"],
        "floor": input_data["floor"],
        "build_year": input_data["build_year"],
        "gu_encoded": GU_ENCODING.get(input_data["gu"], 0),
        "year": year,
        "quarter": quarter
    }])

    pred = model.predict(X)[0]
    return round(max(pred, 0), 2)
