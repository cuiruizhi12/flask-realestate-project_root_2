# File Path: C:\Users\cuiru\Desktop\project_root_2\app\scripts\test_monthly_rent_model.py

import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import mean_absolute_error, r2_score, mean_absolute_percentage_error
from xgboost import XGBRegressor
from sklearn.preprocessing import LabelEncoder
from sklearn.impute import SimpleImputer

# 한글 폰트
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

print("=== 월세 (렌트비) 모델 테스트 학습 + 2025년 검증 ===")

# 데이터 로드
db_path = r"C:\Users\cuiru\Desktop\project_root_2\app\data\db\housing_analytics_v2.db"
conn = sqlite3.connect(db_path)
df = pd.read_sql_query("SELECT * FROM master_feature", conn)
conn.close()

print(f"원본 데이터: {len(df)}건")

# 전처리
if df['monthly_rent'].max() > 10000:
    df['monthly_rent'] /= 100

df['monthly_rent_log'] = np.log1p(df['monthly_rent'])

le_gu = LabelEncoder()
df['gu_cd'] = le_gu.fit_transform(df['gu'])

# 피처 리스트 (49개)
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

# 이상치 제거
upper = df['deposit'].quantile(0.98)
df_clean = df[df['deposit'] <= upper].copy()

# 월세 데이터
monthly_df = df_clean[df_clean['rent_type_cd'] == 2].copy()
print(f"월세 데이터: {len(monthly_df)}건")

# 연도 추출
monthly_df['contract_date'] = pd.to_datetime(monthly_df['contract_date'], format='%Y%m%d', errors='coerce')
monthly_df['year'] = monthly_df['contract_date'].dt.year

# 2025년 검증
test_monthly = monthly_df[monthly_df['year'] == 2025].copy()
train_monthly = monthly_df[monthly_df['year'] < 2025].copy()

print(f"학습 데이터: {len(train_monthly)}건")
print(f"검증 데이터 (2025년): {len(test_monthly)}건")

if len(test_monthly) == 0:
    print("2025년 월세 데이터 없음 – 전체 데이터로 학습만")
    train_monthly = monthly_df
    test_monthly = pd.DataFrame()

# 결측치 처리
imputer = SimpleImputer(strategy='median')
X_train = pd.DataFrame(imputer.fit_transform(train_monthly[features]), columns=features)
y_train = train_monthly['monthly_rent_log']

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
print("월세 모델 학습 완료 (테스트용)")

# 검증
if len(test_monthly) > 0:
    X_test = pd.DataFrame(imputer.transform(test_monthly[features]), columns=features)
    y_test = test_monthly['monthly_rent_log']

    pred_log = model.predict(X_test)
    pred = np.expm1(pred_log)
    true = np.expm1(y_test)

    mae = mean_absolute_error(true, pred)
    r2 = r2_score(true, pred)
    mape = mean_absolute_percentage_error(true + 1e-8, pred + 1e-8) * 100

    print(f"\n=== 2025년 월세 예측 성능 ===")
    print(f"R²: {r2:.4f}")
    print(f"MAE: {mae:,.0f}만원")
    print(f"MAPE: {mape:.2f}%")

    plt.figure(figsize=(10, 8))
    sns.scatterplot(x=true, y=pred, alpha=0.6)
    plt.plot([true.min(), true.max()], [true.min(), true.max()], 'r--', lw=2)
    plt.title(f'2025년 월세 예측 vs 실제 (R²={r2:.4f}, MAE={mae:,.0f}만원)')
    plt.xlabel('실제 월세 (만원)')
    plt.ylabel('예측 월세 (만원)')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()

print("\n테스트 완료! 결과 만족하면 피클 저장 코드 실행하세요.")