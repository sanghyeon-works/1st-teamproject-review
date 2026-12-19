import pandas as pd
import sys
import os

# 현재 파일(sql/sample_query.py)의 상위 폴더를 경로에 추가
sys.path.append(os.path.dirname(os.path.abspath(os.path.dirname(__file__))))
from database.db_connection import get_connection


def fetch_age_ranking():
    """1. 20대 이하 브랜드 선호도 조회

    주의: Age_Registration 테이블은 같은 age_group/ranking 조합 안에
    gubun='브랜드'(브랜드 랭킹)와 gubun='모델'(모델 랭킹) 데이터가 함께 들어있습니다.
    이 함수는 "브랜드 선호도"만 보여줘야 하므로 반드시 gubun='브랜드' 조건이
    필요합니다. 이 조건이 빠지면 브랜드 랭킹과 모델 랭킹이 뒤섞여 순위가
    중복되고(예: 1위가 두 번 나옴) 등록대수도 서로 다른 두 종류가 섞여
    출력되는 문제가 있었습니다.
    """
    conn = get_connection()
    if not conn:
        print("DB 연결에 실패했습니다.")
        return None

    try:
        sql = """
            SELECT a.age_group     AS '연령대',
                   b.brand_name    AS '브랜드명',
                   a.ranking       AS '순위',
                   a.age_reg_count AS '등록대수'
            FROM Age_Registration a
            JOIN Brand b ON a.brand_id = b.brand_id
            WHERE a.age_group = '20대 이하'
              AND a.gubun = '브랜드'
              AND a.brand_id IS NOT NULL
            ORDER BY a.ranking ASC
        """
        # 주의: get_connection()은 cursorclass=DictCursor로 연결을 맺습니다.
        # pd.read_sql(sql, con=conn)을 DictCursor 연결에 그대로 쓰면 pandas가
        # fetchall()로 받은 dict 행을 위치 기반 시퀀스로 잘못 해석해서
        # (dict를 순회하면 키만 나오므로) 모든 행의 값이 컬럼명 문자열 자체로
        # 채워지는 버그가 있었습니다. cursor.execute + fetchall로 직접
        # DictCursor 결과(dict 리스트)를 받아 DataFrame으로 변환합니다.
        with conn.cursor() as cursor:
            cursor.execute(sql)
            rows = cursor.fetchall()
        df = pd.DataFrame(rows)
        print("\n📊 [분석 1] 20대 이하 브랜드 선호도 데이터")
        print("-" * 50)
        print(df.to_string(index=False))
        print("-" * 50)
        return df
    except Exception as e:
        print(f"데이터 조회 중 오류 발생: {e}")
        return None
    finally:
        conn.close()


def fetch_gender_model_ranking():
    """2. 성별 자동차 모델 선호도 TOP 10 조회"""
    conn = get_connection()
    if not conn:
        print("DB 연결에 실패했습니다.")
        return None

    try:
        cursor = conn.cursor()
        sql = """
            SELECT gr.gender, b.brand_name, cm.model_name, gr.ranking, gr.gender_reg_count
            FROM Gender_Registration gr
            JOIN Brand b ON gr.brand_id = b.brand_id
            JOIN Car_Model cm ON gr.model_id = cm.model_id
            WHERE gr.gubun = '모델'
            ORDER BY gr.gender, gr.ranking
            LIMIT 10
        """
        cursor.execute(sql)
        rows = cursor.fetchall()

        if not rows:
            print("\n👫 [분석 2] 성별 자동차 모델 선호도 ➡️ 데이터가 없습니다.")
            return None

        df = pd.DataFrame(rows, columns=["gender", "brand_name", "model_name", "ranking", "gender_reg_count"])
        df = df.rename(columns={
            "gender":           "성별",
            "brand_name":       "브랜드명",
            "model_name":       "모델명",
            "ranking":          "순위",
            "gender_reg_count": "등록대수",
        })

        print("\n👫 [분석 2] 성별 자동차 모델 선호도 TOP 10")
        print("-" * 75)
        print(df.to_string(index=False))
        print("-" * 75)
        return df
    except Exception as e:
        print(f"데이터 조회 중 오류 발생: {e}")
        return None
    finally:
        conn.close()


def fetch_monthly_sales_trend():
    """3. 월별 전체 자동차 판매량 추이 조회"""
    conn = get_connection()
    if not conn:
        return None
    try:
        cursor = conn.cursor()
        sql = """
            SELECT year, month, SUM(monthly_reg_count) AS total_sales
            FROM Monthly_Model_Registration
            GROUP BY year, month
            ORDER BY year, month
        """
        cursor.execute(sql)
        rows = cursor.fetchall()

        if not rows:
            print("\n📈 [분석 3] 월별 전체 자동차 판매량 추이 ➡️ 데이터가 없습니다.")
            return None

        df = pd.DataFrame(rows, columns=["year", "month", "total_sales"])
        df = df.rename(columns={"year": "연도", "month": "월", "total_sales": "총판매량"})
        print("\n📈 [분석 3] 월별 전체 자동차 판매량 추이")
        print("-" * 50)
        print(df.to_string(index=False))
        print("-" * 50)
        return df
    except Exception as e:
        print(f"데이터 조회 중 오류 발생: {e}")
        return None
    finally:
        conn.close()


def fetch_brand_market_share():
    """4. 브랜드별 전체 점유율 조회"""
    conn = get_connection()
    if not conn:
        return None
    try:
        cursor = conn.cursor()
        sql = """
            SELECT brand_name,
                   SUM(monthly_reg_count)                              AS total,
                   ROUND(SUM(monthly_reg_count) * 100.0 /
                         (SELECT SUM(monthly_reg_count) FROM Monthly_Model_Registration), 2) AS share_pct
            FROM Monthly_Model_Registration
            GROUP BY brand_name
            ORDER BY total DESC
        """
        cursor.execute(sql)
        rows = cursor.fetchall()

        if not rows:
            print("\n🏆 [분석 4] 브랜드별 시장 점유율 ➡️ 데이터가 없습니다.")
            return None

        df = pd.DataFrame(rows, columns=["brand_name", "total", "share_pct"])
        df = df.rename(columns={
            "brand_name": "브랜드",
            "total":      "총등록대수",
            "share_pct":  "점유율(%)",
        })
        print("\n🏆 [분석 4] 브랜드별 시장 점유율")
        print("-" * 50)
        print(df.to_string(index=False))
        print("-" * 50)
        return df
    except Exception as e:
        print(f"데이터 조회 중 오류 발생: {e}")
        return None
    finally:
        conn.close()


if __name__ == "__main__":
    print("🚀 데이터 분석용 쿼리 조회를 시작합니다.")
    fetch_age_ranking()
    fetch_gender_model_ranking()
    fetch_monthly_sales_trend()
    fetch_brand_market_share()
