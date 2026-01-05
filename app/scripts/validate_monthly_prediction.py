# File Path: C:\Users\cuiru\Desktop\project_root_2\app\scripts\train_and_validate_monthly.py

import sqlite3
import pandas as pd
import numpy as np
import joblib
import os
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import mean_absolute_error, r2_score
from xgboost import XGBRegressor
from sklearn.preprocessing import LabelEncoder
from sklearn.impute import SimpleImputer

# 한글 폰트 설정
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

print("=== 월세 모델 재학습 + 2025년 검증 시작 ===")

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

# 피처 리스트 (49개 정확히)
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

# 3. 이상치 제거 강화
upper = df['deposit'].quantile(0.98)
df_clean = df[df['deposit'] <= upper].copy()
print(f"이상치 제거 후: {len(df_clean)}건")

# 4. 월세 데이터 추출
monthly_df = df_clean[df_clean['rent_type_cd'] == 2].copy()
print(f"월세 데이터: {len(monthly_df)}건")

if len(monthly_df) == 0:
    print("월세 데이터가 없습니다.")
    exit()

# 5. 연도 추출
monthly_df['contract_date'] = pd.to_datetime(monthly_df['contract_date'], format='%Y%m%d', errors='coerce')
monthly_df['year'] = monthly_df['contract_date'].dt.year

# 2025년 검증 데이터
test_monthly = monthly_df[monthly_df['year'] == 2025].copy()
train_monthly = monthly_df[monthly_df['year'] < 2025].copy()

print(f"학습 데이터 (~2024년): {len(train_monthly)}건")
print(f"검증 데이터 (2025년): {len(test_monthly)}건")

if len(test_monthly) == 0:
    print("2025년 월세 데이터 없음 – 전체 데이터로 학습만 진행")
    train_monthly = monthly_df
    test_monthly = pd.DataFrame()  # 검증 없음

# 6. 결측치 처리
imputer = SimpleImputer(strategy='median')
X_train = pd.DataFrame(imputer.fit_transform(train_monthly[features]), columns=features)
y_train = train_monthly[['deposit_log', 'monthly_rent_log']]

# 모델 학습
model = XGBRegressor(
    n_estimators=2000,
    learning_rate=0.03,
    max_depth=10,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42,
    n_jobs=-1
)
model.fit(X_train, y_train)
print("월세 모델 학습 완료")

# 피클 저장
model_dir = r"C:\Users\cuiru\Desktop\project_root_2\ml_model\models"
os.makedirs(model_dir, exist_ok=True)
joblib.dump(model, os.path.join(model_dir, "wolse_pipeline.pkl"))
joblib.dump(imputer, os.path.join(model_dir, "imputer.pkl"))
print("피클 파일 저장 완료")

# 7. 2025년 검증 (데이터 있으면)
if len(test_monthly) > 0:
    X_test = pd.DataFrame(imputer.transform(test_monthly[features]), columns=features)
    y_test = test_monthly[['deposit_log', 'monthly_rent_log']]

    pred_log = model.predict(X_test)
    pred_dep = np.expm1(pred_log[:, 0])
    pred_rent = np.expm1(pred_log[:, 1])
    true_dep = np.expm1(y_test['deposit_log'])
    true_rent = np.expm1(y_test['monthly_rent_log'])

    mae_dep = mean_absolute_error(true_dep, pred_dep)
    mae_rent = mean_absolute_error(true_rent, pred_rent)

    print(f"\n=== 2025년 월세 예측 성능 ===")
    print(f"보증금 MAE: {mae_dep:,.0f}만원")
    print(f"월세 MAE: {mae_rent:,.0f}만원")

    # 시각화
    plt.figure(figsize=(12, 5))
    plt.subplot(1, 2, 1)
    sns.scatterplot(x=true_dep, y=pred_dep, alpha=0.6)
    plt.plot([true_dep.min(), true_dep.max()], [true_dep.min(), true_dep.max()], 'r--')
    plt.title(f'2025년 월세 보증금 예측 (MAE={mae_dep:,.0f}만원)')
    plt.xlabel('실제')
    plt.ylabel('예측')

    plt.subplot(1, 2, 2)
    sns.scatterplot(x=true_rent, y=pred_rent, alpha=0.6, color='green')
    plt.plot([true_rent.min(), true_rent.max()], [true_rent.min(), true_rent.max()], 'r--')
    plt.title(f'2025년 월세 예측 (MAE={mae_rent:,.0f}만원)')
    plt.xlabel('실제')
    plt.ylabel('예측')

    plt.tight_layout()
    save_path = '2025_monthly_validation.png'
    plt.savefig(save_path, dpi=300)
    print(f"그래프 저장 완료: {os.path.abspath(save_path)}")
    plt.show()
else:
    print("2025년 데이터 없어 검증 생략 – 모델만 저장됨")

print("\n월세 모델 작업 완료!")
print("웹에서 월세 매물 클릭해서 예측 확인하세요!")