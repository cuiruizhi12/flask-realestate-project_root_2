# ============================================================
# File Path: app/views/project/predict_views.py
# Description:
# - 전월세 예측 지도
# - 실시간 예측 API
# ============================================================

from flask import Blueprint, render_template, request, jsonify, current_app
import sqlite3
import os
from app.services.realtime_predict import predict_realtime

bp = Blueprint("predict", __name__, url_prefix="/predict")


# ------------------------------------------------------------
# 지도 페이지
# ------------------------------------------------------------
@bp.route("/map")
def predict_map():
    return render_template("project/predict_map.html")


# ------------------------------------------------------------
# 지도 매물 로드
# ------------------------------------------------------------
@bp.route("/api/properties", methods=["GET"])
def load_properties():
    db_path = os.path.join(
        current_app.root_path, "data", "db", "housing_analytics_v2.db"
    )

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    rows = conn.execute("""
        SELECT
            id,
            building_name,
            gu,
            area_m2,
            floor,
            build_year,
            rent_type,
            deposit,
            monthly_rent,
            lat,
            lng
        FROM real_estate
        WHERE lat IS NOT NULL AND lng IS NOT NULL
        LIMIT 1000
    """).fetchall()

    conn.close()
    return jsonify([dict(r) for r in rows])


# ------------------------------------------------------------
# 실시간 예측 API
# ------------------------------------------------------------
@bp.route("/api/realtime_predict", methods=["GET"])
def realtime_predict_api():
    try:
        input_data = {
            "area_m2": float(request.args["area_m2"]),
            "floor": int(request.args["floor"]),
            "build_year": int(request.args["build_year"]),
            "gu": request.args.get("gu", "은평구"),
            "y_quarter": int(request.args.get("y_quarter", 20261))
        }

        rent_type = request.args["rent_type"]

        if rent_type == "jeonse":
            pred = predict_realtime(input_data, "jeonse")
            return jsonify({"prediction": pred})

        if rent_type == "wolse":
            dep = predict_realtime(input_data, "monthly_deposit")
            rent = predict_realtime(input_data, "monthly_rent")
            return jsonify({
                "monthly_deposit": dep,
                "monthly_rent": rent
            })

        return jsonify({"error": "invalid rent_type"}), 400

    except Exception as e:
        current_app.logger.error(f"[ERROR] realtime_predict 실패: {e}")
        return jsonify({"error": str(e)}), 500
