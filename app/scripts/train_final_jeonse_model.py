# File Path: C:\Users\cuiru\Desktop\project_root_2\app\scripts\train_final_jeonse_model.py

import sqlite3
import pandas as pd
import numpy as np
import joblib
import os
from xgboost import XGBRegressor
from sklearn.preprocessing import LabelEncoder
from sklearn.impute import SimpleImputer

# 한글 폰트 (시각화 필요 없으니 주석 처리 가능)
# plt.rcParams['font.family'] = 'Malgun Gothic'
# plt.rcParams['axes.unicode_minus'] = False

# 1. 데이터 로드
db_path = r"C:\Users\cuiru\Desktop\project_root_2\app\data\db\housing_analytics_v2.db"
conn = sqlite3.connect(db_path)
df = pd.read_sql_query("SELECT * FROM master_feature", conn)
conn.close()

print(f"원본 데이터: {len(df)}건")

# 2. 기본 전처리
if df['deposit'].max() > 1000000:
    df['deposit'] /= 10000

df['deposit_log'] = np.log1p(df['deposit'])

le_gu = LabelEncoder()
df['gu_cd'] = le_gu.fit_transform(df['gu'])

# 정확한 피처 리스트 (49개)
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

# 3. 이상치 제거 강화 (98%)
upper = df['deposit'].quantile(0.98)
df_clean = df[df['deposit'] <= upper].copy()
print(f"이상치 제거 후: {len(df_clean)}건")

# 4. 전세 데이터만 추출 (모든 연도 포함 – 2020~2025 전체)
jeonse_df = df_clean[df_clean['rent_type_cd'] == 1].copy()
print(f"전세 데이터 (전체 연도): {len(jeonse_df)}건")

if len(jeonse_df) == 0:
    print("전세 데이터가 없습니다.")
    exit()

# 5. 결측치 처리 (중앙값 – 이상치 영향 최소화)
imputer = SimpleImputer(strategy='median')
X = pd.DataFrame(imputer.fit_transform(jeonse_df[features]), columns=features)
y = jeonse_df['deposit_log']

# 6. 최종 모델 학습 (성능 강화 파라미터)
model = XGBRegressor(
    n_estimators=2000,
    learning_rate=0.03,
    max_depth=10,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42,
    n_jobs=-1
)
model.fit(X, y)

print("최종 전세 모델 학습 완료")

# 7. 피클 저장 (기존 파일 덮어쓰기)
model_dir = r"C:\Users\cuiru\Desktop\project_root_2\ml_model\models"
os.makedirs(model_dir, exist_ok=True)

joblib.dump(model, os.path.join(model_dir, "jeonse_pipeline.pkl"))
joblib.dump(imputer, os.path.join(model_dir, "imputer.pkl"))

print("피클 파일 저장 완료: jeonse_pipeline.pkl")
print("이제 웹에서 최신 전세 예측 사용 가능!")