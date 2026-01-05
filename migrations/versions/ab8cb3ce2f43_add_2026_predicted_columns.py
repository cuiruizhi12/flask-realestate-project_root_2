# File: migrations/versions/ab8cb3ce2f43_add_2026_predicted_columns.py
# 설명: real_estate 테이블에 2026년 예측 컬럼 추가

from alembic import op
import sqlalchemy as sa

revision = 'ab8cb3ce2f43'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # 2026 전세 보증금 예측
    op.add_column(
        'real_estate',
        sa.Column('deposit_26q1', sa.Float(), nullable=True)
    )
    op.add_column(
        'real_estate',
        sa.Column('deposit_26q2', sa.Float(), nullable=True)
    )
    op.add_column(
        'real_estate',
        sa.Column('deposit_26q3', sa.Float(), nullable=True)
    )
    op.add_column(
        'real_estate',
        sa.Column('deposit_26q4', sa.Float(), nullable=True)
    )

    # 2026 월세 예측
    op.add_column(
        'real_estate',
        sa.Column('monthly_rent_26q1', sa.Float(), nullable=True)
    )
    op.add_column(
        'real_estate',
        sa.Column('monthly_rent_26q2', sa.Float(), nullable=True)
    )
    op.add_column(
        'real_estate',
        sa.Column('monthly_rent_26q3', sa.Float(), nullable=True)
    )
    op.add_column(
        'real_estate',
        sa.Column('monthly_rent_26q4', sa.Float(), nullable=True)
    )


def downgrade():
    # upgrade에서 추가한 컬럼만 제거 (역순 권장)
    op.drop_column('real_estate', 'monthly_rent_26q4')
    op.drop_column('real_estate', 'monthly_rent_26q3')
    op.drop_column('real_estate', 'monthly_rent_26q2')
    op.drop_column('real_estate', 'monthly_rent_26q1')

    op.drop_column('real_estate', 'deposit_26q4')
    op.drop_column('real_estate', 'deposit_26q3')
    op.drop_column('real_estate', 'deposit_26q2')
    op.drop_column('real_estate', 'deposit_26q1')
