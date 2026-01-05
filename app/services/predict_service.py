# File Path: C:\Users\cuiru\Desktop\project_root_2\app\services\predict_service.py

import os
import joblib
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL_DIR = os.path.join(BASE_DIR, "ml_model", "models")

MODELS = {
    'jeonse': os.path.join(MODEL_DIR, "jeonse_pipeline.pkl"),
    'monthly_dep': os.path.join(MODEL_DIR, "wolse_pipeline.pkl"),
    'monthly_rent': os.path.join(MODEL_DIR, "wolse_pipeline.pkl")
}

# 학습 때 사용한 정확한 49개 피처 리스트
EXPECTED_FEATURES = [
    'rent_type_cd', 'area_m2', 'year', 'month', 'y_quarter', 'floor', 'build_year',
    'monthly_sales_amount', 'monthly_sales_count', 'weekday_sales_amount', 'weekend_sales_amount',
    'age20_sales_amount', 'age30_sales_amount', 'age40_sales_amount', 'age50_sales_amount', 'age60_sales_amount',
    'weekday_ratio', 'sales_growth_rate', 'sales_ratio_2030', 'Base_rate', 'GovBond_3y', 'GovBond_10y',
    'CPI_total', 'CPI_core', 'CPI_living', 'PPI', 'age_15_19', 'age_20_24', 'age_25_29', 'age_30_34',
    'age_35_39', 'age_40_44', 'age_45_49', 'between_district_inflow', 'between_district_outflow',
    'net_movement', 'sub_total', 'total_inflow', 'total_outflow', 'unemployment_rate', 'within_district',
    'infra_cnt_total', 'infra_cnt_bus', 'infra_cnt_hospital', 'infra_cnt_mart', 'infra_cnt_police',
    'infra_cnt_schools', 'infra_cnt_subway', 'gu_cd'
]

def predict_future_realtime(features, rent_type='jeonse'):
    model_path = MODELS.get(rent_type)
    if not model_path or not os.path.exists(model_path):
        print(f"[WARN] 모델 파일 없음: {model_path}")
        return 0

    try:
        model = joblib.load(model_path)

        df_input = pd.DataFrame([features])

        # 49개 피처 완벽 맞춤
        for col in EXPECTED_FEATURES:
            if col not in df_input.columns:
                df_input[col] = 0.0

        df_input = df_input[EXPECTED_FEATURES]  # 순서 정확히

        prediction = model.predict(df_input)[0]

        if rent_type in ['monthly_dep', 'monthly_rent']:
            idx = 0 if rent_type == 'monthly_dep' else 1
            result = float(prediction[idx]) if len(prediction) > idx else 0
        else:
            result = float(prediction)

        # 로그 역변환 (값이 너무 크면)
        if result > 100000000:
            result = np.expm1(result)

        result = round(result / 10000)

        print(f"[SUCCESS] 예측 성공 ({rent_type}): {result}만원")
        return result

    except Exception as e:
        print(f"[ERROR] 예측 실패 ({rent_type}): {e}")
        return 0