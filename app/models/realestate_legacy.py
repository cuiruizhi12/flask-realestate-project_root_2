# app/services/realtime_predict.py (기존 유지하되, 리스트에서 호출 가능하게 구성)
import pandas as pd
from app.ml_model.runtime_models import get_model
from app.ml_model.feature_schema import JEONSE_FEATURES, WOLSE_FEATURES


def predict_realtime(input_data: dict, rent_type: str):
    model = get_model(rent_type)
    if model is None: raise ValueError("모델 로드 실패")

    features = JEONSE_FEATURES if rent_type == "jeonse" else WOLSE_FEATURES

    try:
        df = pd.DataFrame([input_data])
        X = df[features]
        pred = model.predict(X)[0]
        return round(float(pred), 2)
    except Exception as e:
        return 0