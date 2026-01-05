# ============================================================
# File: app/db/utils/copy_tables_to_housing.py
# Description:
# - real_estate.db 에 있는
#   loan_crawling, policy_crawling 테이블을
#   housing_analytics.db 로 완전 복사
# ============================================================

from sqlalchemy import create_engine, text

# ------------------------------------------------------------
# 대상 DB
# ------------------------------------------------------------
target_db_path = r"C:\Users\cuiru\Desktop\project_root_2\app\db\housing_analytics.db"

engine = create_engine(f"sqlite:///{target_db_path}")

with engine.begin() as conn:

    # 원본 DB 연결
    conn.execute(text("""
        ATTACH DATABASE 'C:/Users/cuiru/Desktop/db/real_estate.db'
        AS source
    """))

    # --------------------------------------------------------
    # 기존 테이블 삭제 (중요)
    # --------------------------------------------------------
    conn.execute(text("DROP TABLE IF EXISTS loan_crawling"))
    conn.execute(text("DROP TABLE IF EXISTS policy_crawling"))

    # --------------------------------------------------------
    # 테이블 + 데이터 새로 생성
    # --------------------------------------------------------
    conn.execute(text("""
        CREATE TABLE loan_crawling AS
        SELECT * FROM source.loan_crawling
    """))

    conn.execute(text("""
        CREATE TABLE policy_crawling AS
        SELECT * FROM source.policy_crawling
    """))

    # 연결 해제
    conn.execute(text("DETACH DATABASE source"))

print("✅ 테이블 + 데이터 복사 완료")
