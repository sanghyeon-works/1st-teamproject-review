# ==========================================
# DB 연결 모듈 (pymysql 통일)
# ==========================================
# .env 파일에서 DB 설정을 읽어옵니다.
# 프로젝트 루트에 .env 파일을 만들어 아래 형식으로 작성하세요:
#
#   DB_HOST=localhost
#   DB_USER=skn_ai
#   DB_PASSWORD=your_password
#   DB_NAME=cardb
#
import os
import pymysql
from dotenv import load_dotenv

load_dotenv()  # .env 파일 자동 로드


def get_connection():
    """
    MySQL 데이터베이스에 연결하고 connection 객체를 반환하는 함수.
    환경변수(.env)에서 DB 설정을 읽어옵니다.
    DB_PASSWORD 미설정 시 빈 문자열로 연결을 시도하므로 반드시 .env를 작성하세요.
    """
    try:
        conn = pymysql.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER", "skn_ai"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "cardb"),
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
        )
        return conn
    except Exception as e:
        print(f"데이터베이스 연결 실패: {e}")
        return None
