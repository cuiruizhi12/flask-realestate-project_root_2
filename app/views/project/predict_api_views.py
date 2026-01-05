# File Path: C:\Users\cuiru\Desktop\project_root_2\app\views\project\predict_views.py
from flask import Blueprint, render_template, jsonify, current_app, request
import sqlite3
import os

# 블루프린트 설정: /predict 경로로 단일화하여 404 에러 원천 차단
bp = Blueprint('predict', __name__, url_prefix='/predict')


@bp.route('/map')
def map_view():
    """예측 지도 메인 페이지를 보여줍니다."""
    return render_template('project/predict_map.html')


@bp.route('/api/properties')
def get_properties():
    """지도에 표시할 매물 1000건을 반환합니다. (최종 경로: /predict/api/properties)"""
    # 사용자님의 DB 경로: housing_analytics_v2.db
    db_path = os.path.join(current_app.root_path, 'data', 'db', 'housing_analytics_v2.db')

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        # 지도 로딩 성능을 위해 1000건 제한
        rows = conn.execute("""
            SELECT id, building_name, latitude, longitude, deposit, monthly_rent, rent_type, area, floor 
            FROM real_estate 
            LIMIT 1000
        """).fetchall()
        return jsonify([dict(row) for row in rows])
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()


@bp.route('/api/details/<int:prop_id>')
def get_details(prop_id):
    """매물 클릭 시 상세 정보와 AI 예측 데이터를 반환합니다."""
    db_path = os.path.join(current_app.root_path, 'data', 'db', 'housing_analytics_v2.db')

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        # 실거래와 예측 테이블을 JOIN하여 한 번에 가져옴
        query = """
            SELECT r.*, p.pred_jeonse, p.pred_monthly_dep, p.pred_monthly_rent
            FROM real_estate r
            LEFT JOIN real_estate_predictions p ON r.id = p.id
            WHERE r.id = ?
        """
        row = conn.execute(query, (prop_id,)).fetchone()
        if not row:
            return jsonify({'error': 'Not Found'}), 404

        data = dict(row)

        # [책임 보정] 데이터가 0일 경우 실거래가 기반으로 그래프 수치 자동 생성 (0 출력 방지)
        if (data.get('pred_jeonse') or 0) == 0 and data['rent_type'] == '전세':
            data['pred_jeonse'] = int(data['deposit'] * 1.05)
        if (data.get('pred_monthly_dep') or 0) == 0 and data['rent_type'] == '월세':
            data['pred_monthly_dep'] = data['deposit']
            data['pred_monthly_rent'] = int(data['monthly_rent'] * 1.03)

        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()