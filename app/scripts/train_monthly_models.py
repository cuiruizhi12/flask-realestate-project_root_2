# File Path: C:\Users\cuiru\Desktop\project_root_2\app\scripts\train_monthly_models.py

import sqlite3
import pandas as pd
import numpy as np
import joblib
import os
from xgboost import XGBRegressor
from sklearn.preprocessing import LabelEncoder
from sklearn.impute import SimpleImputer

print("월세 모델 학습 시작 – 보증금/월세 따로 학습")

# 1. 데이터 로드
db_path = r"C:\Users\cuiru\Desktop\project_root_2\app\data\db\housing_analytics_v2.db"
conn = sqlite3.connect(db_path)
df = pd.read_sql_query("SELECT * FROM master_feature", conn)
conn.close()

print(f"원본 데이터: {len(df)}건")

# 2. 전처리
if df['deposit'].max() > 1000000:
    df['deposit'] /= 10000
if df['monthly_rent'].max() > 10000:
    df['monthly_rent'] /= 100

df['deposit_log'] = np.log1p(df['deposit'])
df['monthly_rent_log'] = np.log1p(df['monthly_rent'])

le_gu = LabelEncoder()
df['gu_cd'] = le_gu.fit_transform(df['gu'])

# 피처 리스트 (49개 – 너가 준 거 그대로)
features = [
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

print(f"사용 피처 수: {len(features)}개")

# 3. 이상치 제거 (월세는 보증금 기준으로 제거)
upper = df['deposit'].quantile(0.98)
df_clean = df[df['deposit'] <= upper].copy()
print(f"이상치 제거 후: {len(df_clean)}건")

# 4. 월세 데이터만 추출
monthly_df = df_clean[df_clean['rent_type_cd'] == 2].copy()
print(f"월세 데이터: {len(monthly_df)}건")

if len(monthly_df) == 0:
    print("월세 데이터가 없습니다.")
    exit()

# 5. 결측치 처리 (중앙값)
imputer = SimpleImputer(strategy='median')

X = pd.DataFrame(imputer.fit_transform(monthly_df[features]), columns=features)

# 6. 보증금 모델 학습
y_dep = monthly_df['deposit_log']
model_dep = XGBRegressor(
    n_estimators=2000,
    learning_rate=0.03,
    max_depth=10,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42,
    n_jobs=-1
)
model_dep.fit(X, y_dep)
print("월세 보증금 모델 학습 완료")

# 7. 월세(렌트비) 모델 학습
y_rent = monthly_df['monthly_rent_log']
model_rent = XGBRegressor(
    n_estimators=2000,
    learning_rate=0.03,
    max_depth=10,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42,
    n_jobs=-1
)
model_rent.fit(X, y_rent)
print("월세 월세액 모델 학습 완료")

# 8. 피클 저장
model_dir = r"C:\Users\cuiru\Desktop\project_root_2\ml_model\models"
os.makedirs(model_dir, exist_ok=True)

joblib.dump(model_dep, os.path.join(model_dir, "monthly_deposit_pipeline.pkl"))
joblib.dump(model_rent, os.path.join(model_dir, "monthly_rent_pipeline.pkl"))
joblib.dump(imputer, os.path.join(model_dir, "imputer_monthly.pkl"))

print("\n월세 모델 2개 저장 완료!")
print("- monthly_deposit_pipeline.pkl (보증금 예측)")
print("- monthly_rent_pipeline.pkl (월세 예측)")
print("이제 웹에서 월세 예측 정상 작동할 거예요!")