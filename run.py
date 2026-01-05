# run.py
# Flask 앱 실행 파일

from app import create_app

app = create_app()

# ← 반드시 이 부분 추가! 서버를 실제로 실행하는 코드
if __name__ == "__main__":
    print("🚀 Flask 서버 시작 중...")
    print("👉 접속 주소: http://127.0.0.1:5000")
    app.run(
        host="0.0.0.0",   # 외부에서 접속 가능하게 (필요시)
        port=5000,
        debug=True        # 개발 중에는 True (에러 상세 표시)
    )