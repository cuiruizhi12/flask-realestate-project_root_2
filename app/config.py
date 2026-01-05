import os

basedir = os.path.abspath(os.path.dirname(__file__))

# 프로젝트 최상위 폴더로 한 단계 올라감 (config.py가 app/ 안에 있다고 가정)
PROJECT_ROOT = os.path.dirname(basedir)

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-secret-key"

    # 프로젝트 루트 아래 db 폴더에 db 파일 생성
    DB_PATH = os.path.join(PROJECT_ROOT, "db", "real_estate.db")
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DB_PATH.replace(os.sep, '/')}"

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False  # 디버깅 필요할 때 True로 변경

# 개발용 설정 (필요하면 따로 분리)
class DevelopmentConfig(Config):
    DEBUG = True
    # 필요하면 더 느슨한 설정 추가

# 배포용 설정
class ProductionConfig(Config):
    DEBUG = False
    # SECRET_KEY는 반드시 환경변수로 강제
    SECRET_KEY = os.environ.get("SECRET_KEY")  # 없으면 에러 나게

# 사용 예시 (app/__init__.py 등에서)
# app.config.from_object('config.DevelopmentConfig')