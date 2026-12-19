# ==========================================
# DB 쿼리 모듈 (pymysql 통일)
# ==========================================
from contextlib import contextmanager

from db_connection import get_connection as _get_connection


@contextmanager
def get_connection():
    """
    DB 커넥션을 컨텍스트 매니저로 반환.

    주의: pymysql의 Connection.__enter__/__exit__는 DB-API 표준과 달리
    커넥션을 자동으로 close()하지 않고 커밋/롤백만 수행합니다.
    그래서 예전 코드처럼 `with _get_connection() as conn:`으로 pymysql
    커넥션 객체를 직접 with에 넘기면, 함수가 호출될 때마다 새로 연 커넥션이
    닫히지 않고 계속 쌓여 MySQL의 max_connections를 초과할 수 있습니다.

    이 함수는 그 문제를 막기 위해 직접 컨텍스트 매니저를 구현해서
    finally 블록에서 반드시 conn.close()를 호출합니다. 이 모듈의 함수들은
    기존과 동일하게 `with get_connection() as conn:` 형태로 그대로 사용하면 됩니다.

    db_connection.get_connection()은 실패 시 None을 반환하지만,
    여기서는 실패를 명확한 예외로 바꿔서 상위(페이지)의 try/except가
    오류 메시지를 표시할 수 있게 합니다.
    """
    conn = _get_connection()
    if conn is None:
        raise ConnectionError(
            "데이터베이스 연결에 실패했습니다. .env 파일의 DB 설정을 확인하세요."
        )
    try:
        yield conn
    finally:
        conn.close()


# ── 브랜드 (Brand) ────────────────────────────────────────────

def get_all_brands():
    """전체 브랜드 조회"""
    query = "SELECT brand_id, brand_name FROM Brand ORDER BY brand_id"
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            return cur.fetchall()


def get_brand_by_id(brand_id: int):
    """브랜드 ID로 단건 조회"""
    query = "SELECT brand_id, brand_name FROM Brand WHERE brand_id = %s"
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (brand_id,))
            return cur.fetchone()


# ── 모델 (Car_Model) ──────────────────────────────────────────

def get_models_by_brand(brand_id: int):
    """특정 브랜드의 모델 목록 조회"""
    query = """
        SELECT cm.model_id, cm.model_name, b.brand_name
        FROM Car_Model cm
        JOIN Brand b ON cm.brand_id = b.brand_id
        WHERE cm.brand_id = %s
        ORDER BY cm.model_id
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (brand_id,))
            return cur.fetchall()


def get_all_models():
    """전체 모델 + 브랜드명 조회"""
    query = """
        SELECT cm.model_id, b.brand_name, cm.model_name
        FROM Car_Model cm
        JOIN Brand b ON cm.brand_id = b.brand_id
        ORDER BY b.brand_name, cm.model_name
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            return cur.fetchall()


# ── 월별 등록 (Monthly_Model_Registration) ────────────────────

def get_monthly_reg_by_model(model_id: int, year: int = None):
    """모델별 월별 등록 수 조회 (연도 필터 선택)"""
    if year:
        query = """
            SELECT mr.year, mr.month, mr.monthly_reg_count,
                   cm.model_name, mr.brand_name
            FROM Monthly_Model_Registration mr
            JOIN Car_Model cm ON mr.model_id = cm.model_id
            WHERE mr.model_id = %s AND mr.year = %s
            ORDER BY mr.year, mr.month
        """
        params = (model_id, year)
    else:
        query = """
            SELECT mr.year, mr.month, mr.monthly_reg_count,
                   cm.model_name, mr.brand_name
            FROM Monthly_Model_Registration mr
            JOIN Car_Model cm ON mr.model_id = cm.model_id
            WHERE mr.model_id = %s
            ORDER BY mr.year, mr.month
        """
        params = (model_id,)

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params)
            return cur.fetchall()


def get_annual_reg_by_brand(year: int):
    """연도별 브랜드별 연간 총 등록 수"""
    query = """
        SELECT mr.brand_name,
               SUM(mr.monthly_reg_count) AS total_reg
        FROM Monthly_Model_Registration mr
        WHERE mr.year = %s
        GROUP BY mr.brand_name
        ORDER BY total_reg DESC
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (year,))
            return cur.fetchall()


def get_available_years():
    """DB에 실제 존재하는 연도 목록을 오름차순으로 반환"""
    query = "SELECT DISTINCT year FROM Monthly_Model_Registration ORDER BY year"
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            return [row["year"] for row in cur.fetchall()]


def get_top_models_total(limit: int = 10, brand_name: str = None):
    """전체(또는 특정 브랜드) 모델 등록 수 합산 TOP N"""
    if brand_name and brand_name != "전체":
        query = """
            SELECT cm.model_name, mr.brand_name,
                   SUM(mr.monthly_reg_count) AS total_reg
            FROM Monthly_Model_Registration mr
            JOIN Car_Model cm ON mr.model_id = cm.model_id
            WHERE mr.brand_name = %s
            GROUP BY mr.model_id, cm.model_name, mr.brand_name
            ORDER BY total_reg DESC
            LIMIT %s
        """
        params = (brand_name, limit)
    else:
        query = """
            SELECT cm.model_name, mr.brand_name,
                   SUM(mr.monthly_reg_count) AS total_reg
            FROM Monthly_Model_Registration mr
            JOIN Car_Model cm ON mr.model_id = cm.model_id
            GROUP BY mr.model_id, cm.model_name, mr.brand_name
            ORDER BY total_reg DESC
            LIMIT %s
        """
        params = (limit,)

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params)
            return cur.fetchall()


def get_top_models_by_month(year: int, month: int, limit: int = 10):
    """특정 연월 등록 수 상위 모델"""
    query = """
        SELECT cm.model_name, mr.brand_name, mr.monthly_reg_count
        FROM Monthly_Model_Registration mr
        JOIN Car_Model cm ON mr.model_id = cm.model_id
        WHERE mr.year = %s AND mr.month = %s
        ORDER BY mr.monthly_reg_count DESC
        LIMIT %s
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (year, month, limit))
            return cur.fetchall()


# ── 연령대별 통계 (Age_Registration) ─────────────────────────

def get_age_reg_by_brand(brand_id: int):
    """브랜드별 연령대 통계"""
    query = """
        SELECT ar.age_group, ar.ranking, ar.age_reg_count, b.brand_name
        FROM Age_Registration ar
        JOIN Brand b ON ar.brand_id = b.brand_id
        WHERE ar.brand_id = %s AND ar.gubun = '브랜드'
        ORDER BY ar.ranking
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (brand_id,))
            return cur.fetchall()


def get_age_reg_by_model(model_id: int):
    """모델별 연령대 통계"""
    query = """
        SELECT ar.age_group, ar.ranking, ar.age_reg_count,
               cm.model_name, b.brand_name
        FROM Age_Registration ar
        JOIN Car_Model cm ON ar.model_id = cm.model_id
        JOIN Brand b ON cm.brand_id = b.brand_id
        WHERE ar.model_id = %s AND ar.gubun = '모델'
        ORDER BY ar.ranking
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (model_id,))
            return cur.fetchall()


def get_top_brands_by_age_group(age_group: str, limit: int = 5):
    """특정 연령대에서 등록 수 상위 브랜드"""
    query = """
        SELECT b.brand_name, ar.ranking, ar.age_reg_count
        FROM Age_Registration ar
        JOIN Brand b ON ar.brand_id = b.brand_id
        WHERE ar.age_group = %s AND ar.gubun = '브랜드'
        ORDER BY ar.ranking
        LIMIT %s
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (age_group, limit))
            return cur.fetchall()


def get_top_models_by_age_group(age_group: str, limit: int = 10):
    """특정 연령대의 등록 수 상위 모델"""
    query = """
        SELECT cm.model_name, b.brand_name, ar.ranking, ar.age_reg_count
        FROM Age_Registration ar
        JOIN Car_Model cm ON ar.model_id = cm.model_id
        JOIN Brand b ON cm.brand_id = b.brand_id
        WHERE ar.age_group = %s AND ar.gubun = '모델'
        ORDER BY ar.ranking
        LIMIT %s
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (age_group, limit))
            return cur.fetchall()


# ── 성별 통계 (Gender_Registration) ───────────────────────────

def get_gender_reg_by_brand(brand_id: int):
    """브랜드별 성별 통계"""
    query = """
        SELECT gr.gender, gr.ranking, gr.gender_reg_count, b.brand_name
        FROM Gender_Registration gr
        JOIN Brand b ON gr.brand_id = b.brand_id
        WHERE gr.brand_id = %s AND gr.gubun = '브랜드'
        ORDER BY gr.gender, gr.ranking
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (brand_id,))
            return cur.fetchall()


def get_gender_reg_by_model(model_id: int):
    """모델별 성별 통계"""
    query = """
        SELECT gr.gender, gr.ranking, gr.gender_reg_count,
               cm.model_name, b.brand_name
        FROM Gender_Registration gr
        JOIN Car_Model cm ON gr.model_id = cm.model_id
        JOIN Brand b ON cm.brand_id = b.brand_id
        WHERE gr.model_id = %s AND gr.gubun = '모델'
        ORDER BY gr.gender, gr.ranking
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (model_id,))
            return cur.fetchall()


def get_top_brands_by_gender(gender: str, limit: int = 10):
    """특정 성별의 등록 수 상위 브랜드"""
    query = """
        SELECT b.brand_name, gr.ranking, gr.gender_reg_count
        FROM Gender_Registration gr
        JOIN Brand b ON gr.brand_id = b.brand_id
        WHERE gr.gender = %s AND gr.gubun = '브랜드'
        ORDER BY gr.ranking
        LIMIT %s
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (gender, limit))
            return cur.fetchall()


def get_top_models_by_gender(gender: str, limit: int = 10):
    """특정 성별의 등록 수 상위 모델"""
    query = """
        SELECT cm.model_name, b.brand_name, gr.ranking, gr.gender_reg_count
        FROM Gender_Registration gr
        JOIN Car_Model cm ON gr.model_id = cm.model_id
        JOIN Brand b ON cm.brand_id = b.brand_id
        WHERE gr.gender = %s AND gr.gubun = '모델'
        ORDER BY gr.ranking
        LIMIT %s
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (gender, limit))
            return cur.fetchall()


# ── FAQ 검색 ──────────────────────────────────────────────────

def search_faq(keyword: str, brand_name: str = None, limit: int = 30):
    """키워드로 FAQ 검색. brand_name 필터 시 Brand JOIN 사용."""
    kw = f"%{keyword}%"

    if brand_name and brand_name != "전체":
        query = """
            SELECT f.faq_id,
                   COALESCE(b.brand_name, '공통') AS brand_name,
                   f.category,
                   f.question,
                   f.answer
            FROM FAQ f
            LEFT JOIN Brand b ON f.brand_id = b.brand_id
            WHERE b.brand_name = %s
              AND (f.category LIKE %s OR f.question LIKE %s OR f.answer LIKE %s)
            ORDER BY f.faq_id
            LIMIT %s
        """
        params = (brand_name, kw, kw, kw, limit)
    else:
        query = """
            SELECT f.faq_id,
                   COALESCE(b.brand_name, '공통') AS brand_name,
                   f.category,
                   f.question,
                   f.answer
            FROM FAQ f
            LEFT JOIN Brand b ON f.brand_id = b.brand_id
            WHERE f.category LIKE %s OR f.question LIKE %s OR f.answer LIKE %s
            ORDER BY f.faq_id
            LIMIT %s
        """
        params = (kw, kw, kw, limit)

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params)
            return cur.fetchall()


def get_faq_columns_debug():
    """디버그용: FAQ 테이블 실제 컬럼 목록 반환"""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SHOW COLUMNS FROM FAQ")
            return [row["Field"] for row in cur.fetchall()]


# ── 실행 예시 ─────────────────────────────────────────────────
if __name__ == "__main__":
    print("=== 전체 브랜드 ===")
    for row in get_all_brands():
        print(row)

    print("\n=== 2024년 1월 등록 수 상위 10 모델 ===")
    for row in get_top_models_by_month(2024, 1):
        print(row)

    print("\n=== 남성 등록 수 상위 5 모델 ===")
    for row in get_top_models_by_gender("남성"):
        print(row)
