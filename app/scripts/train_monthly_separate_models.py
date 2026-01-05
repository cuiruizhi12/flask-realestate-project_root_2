# File Path: C:\Users\cuiru\Desktop\project_root_2\app\scripts\train_monthly_separate_models.py

import sqlite3
import pandas as pd
import numpy as np
import joblib
import os
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.preprocessing import LabelEncoder
from sklearn.impute import SimpleImputer
import matplotlib.pyplot as plt
import seaborn as sns

plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

print("=== 월세 모델 재학습 (보증금/월세 따로) + R² 계산 ===")

# 데이터 로드
db_path = r"C:\Users\cuiru\Desktop\project_root_2\app\data\db\housing_analytics_v2.db"
conn = sqlite3.connect(db_path)
df = pd.read_sql_query("SELECT * FROM master_feature", conn)
conn.close()

print(f"원본 데이터: {len(df)}건")

# 전처리
if df['deposit'].max() > 1000000:
    df['deposit'] /= 10000
if df['monthly_rent'].max() > 10000:
    df['monthly_rent'] /= 100

df['deposit_log'] = np.log1p(df['deposit'])
df['monthly_rent_log'] = np.log1p(df['monthly_rent'])

le_gu = LabelEncoder()
df['gu_cd'] = le_gu.fit_transform(df['gu'])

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

# 이상치 제거
upper = df['deposit'].quantile(0.98)
df_clean = df[df['deposit'] <= upper].copy()

# 월세 데이터
monthly_df = df_clean[df_clean['rent_type_cd'] == 2].copy()
print(f"월세 데이터: {len(monthly_df)}건")

if len(monthly_df) == 0:
    print("월세 데이터 없음")
    exit()

# 연도 추출
monthly_df['contract_date'] = pd.to_datetime(monthly_df['contract_date'], format='%Y%m%d', errors='coerce')
monthly_df['year'] = monthly_df['contract_date'].dt.year

test_monthly = monthly_df[monthly_df['year'] == 2025].copy()
train_monthly = monthly_df[monthly_df['year'] < 2025].copy()

print(f"학습 데이터: {len(train_monthly)}건")
print(f"검증 데이터 (2025년): {len(test_monthly)}건")

imputer = SimpleImputer(strategy='median')

# 보증금 모델 (따로 학습)
X_train = pd.DataFrame(imputer.fit_transform(train_monthly[features]), columns=features)
y_train_dep = train_monthly['deposit_log']

model_dep = XGBRegressor(n_estimators=2000, learning_rate=0.03, max_depth=10, subsample=0.8, colsample_bytree=0.8, random_state=42, n_jobs=-1)
model_dep.fit(X_train, y_train_dep)
print("월세 보증금 모델 학습 완료")

# 월세 (렌트비) 모델 (따로 학습)
y_train_rent = train_monthly['monthly_rent_log']
model_rent = XGBRegressor(n_estimators=2000, learning_rate=0.03, max_depth=10, subsample=0.8, colsample_bytree=0.8, random_state=42, n_jobs=-1)
model_rent.fit(X_train, y_train_rent)
print("월세 월세액 모델 학습 완료")

# 피클 저장
model_dir = r"C:\Users\cuiru\Desktop\project_root_2\ml_model\models"
os.makedirs(model_dir, exist_ok=True)
joblib.dump(model_dep, os.path.join(model_dir, "monthly_deposit_pipeline.pkl"))
joblib.dump(model_rent, os.path.join(model_dir, "monthly_rent_pipeline.pkl"))
joblib.dump(imputer, os.path.join(model_dir, "imputer_monthly.pkl"))
print("월세 모델 2개 저장 완료")

# 검증 + R² 계산
if len(test_monthly) > 0:
    X_test = pd.DataFrame(imputer.transform(test_monthly[features]), columns=features)

    # 보증금
    pred_dep = np.expm1(model_dep.predict(X_test))
    true_dep = np.expm1(test_monthly['deposit_log'])
    mae_dep = mean_absolute_error(true_dep, pred_dep)
    r2_dep = r2_score(true_dep, pred_dep)

    # 월세
    pred_rent = np.expm1(model_rent.predict(X_test))
    true_rent = np.expm1(test_monthly['monthly_rent_log'])
    mae_rent = mean_absolute_error(true_rent, pred_rent)
    r2_rent = r2_score(true_rent, pred_rent)

    print(f"\n=== 2025년 월세 예측 성능 (따로 학습) ===")
    print(f"보증금 R²: {r2_dep:.4f} (약 {max(r2_dep, 0)*100:.1f}%)")
    print(f"보증금 MAE: {mae_dep:,.0f}만원")
    print(f"월세 R²: {r2_rent:.4f} (약 {max(r2_rent, 0)*100:.1f}%)")
    print(f"월세 MAE: {mae_rent:,.0f}만원")

    # 시각화
    plt.figure(figsize=(12, 5))
    plt.subplot(1, 2, 1)
    sns.scatterplot(x=true_dep, y=pred_dep, alpha=0.6)
    plt.plot([true_dep.min(), true_dep.max()], [true_dep.min(), true_dep.max()], 'r--')
    plt.title(f'월세 보증금 예측 (R²={r2_dep:.4f}, MAE={mae_dep:,.0f}만원)')
    plt.xlabel('실제')
    plt.ylabel('예측')

    plt.subplot(1, 2, 2)
    sns.scatterplot(x=true_rent, y=pred_rent, alpha=0.6, color='green')
    plt.plot([true_rent.min(), true_rent.max()], [true_rent.min(), true_rent.max()], 'r--')
    plt.title(f'월세 예측 (R²={r2_rent:.4f}, MAE={mae_rent:,.0f}만원)')
    plt.xlabel('실제')
    plt.ylabel('예측')

    plt.tight_layout()
    plt.savefig('2025_monthly_separate_validation.png', dpi=300)
    print("그래프 저장 완료: 2025_monthly_separate_validation.png")
    plt.show()