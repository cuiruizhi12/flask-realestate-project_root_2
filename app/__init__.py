# app/__init__.py
import os
from flask import Flask
from app.db import db
from flask_migrate import Migrate

def create_app():
    app = Flask(__name__)

    # 환경별 DB 자동 선택
    if os.getenv("DOCKER_ENV") or os.getenv("RUNPOD"):
        app.config["SQLALCHEMY_DATABASE_URI"] = "postgresql://appuser:apppass@db:5432/appdb"
    else:
        base_dir = os.path.abspath(os.path.dirname(__file__))
        db_path = os.path.join(base_dir, "..", "db", "real_estate.db")
        app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path.replace(os.sep, '/')}"

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY") or "dev-secret-key-2025"

    db.init_app(app)
    migrate = Migrate(app, db)

    # =============================================
    # Blueprint 등록 (안전하게 하나씩 import하며 에러 잡기 쉽게)
    # =============================================

    # 기존 프로젝트 뷰
    from app.views.project.main_views import bp as main_bp
    from app.views.project.predict_views import bp as predict_map_bp
    from app.views.project.support_views import bp as project_support_bp
    from app.views.project.inquiry_views import bp as inquiry_bp
    from app.views.project.login_views import bp as login_bp

    # Generative AI 뷰들
    from app.views.generative_ai.text_views import bp as text_bp
    from app.views.generative_ai.translate_views import bp as translate_bp
    from app.views.generative_ai.sentiment_views import bp as sentiment_bp
    from app.views.generative_ai.ner_views import bp as ner_bp
    from app.views.generative_ai.keyword_writer_views import bp as keyword_writer_bp

    # qa_views는 qa_bp로 정의되어 있음 → 이름 맞춤!
    from app.views.generative_ai.qa_views import qa_bp

    # trend_views → bp 이름 확인 필수!
    try:
        from app.views.generative_ai.trend_views import bp as trend_bp
        print("[INIT] trend_views blueprint 성공적으로 로드됨")
    except ImportError as e:
        print(f"[INIT] trend_views import 실패: {e}")
        print("[INIT] → trend_views.py 파일에 'bp = Blueprint(...)' 가 있는지 확인하세요!")
        raise

    # 부동산 LLM API 뷰
    from app.views.generative_ai.realestate_llm_views import bp as realestate_llm_bp

    # =============================================
    # Blueprint 실제 등록
    # =============================================
    app.register_blueprint(main_bp)
    app.register_blueprint(predict_map_bp)
    app.register_blueprint(project_support_bp)
    app.register_blueprint(inquiry_bp)
    app.register_blueprint(login_bp)

    app.register_blueprint(text_bp)
    app.register_blueprint(translate_bp)
    app.register_blueprint(sentiment_bp)
    app.register_blueprint(ner_bp)
    app.register_blueprint(keyword_writer_bp)
    app.register_blueprint(qa_bp)          # 이름 맞춤
    app.register_blueprint(trend_bp)
    app.register_blueprint(realestate_llm_bp)

    print("[INIT] 모든 Blueprint 등록 완료!")
    return app