from pathlib import Path
import csv
import os

import pymysql
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

# CSV 파일 경로 설정
DANAWA_MODEL_CSV = BASE_DIR / "../data/processed/danawa_model_clean.csv"
DANAWA_BRAND_CSV = BASE_DIR / "../data/processed/danawa_brand_clean.csv"
NICE_AGE_CSV     = BASE_DIR / "../data/processed/nice_age_clean.csv"
NICE_GENDER_CSV  = BASE_DIR / "../data/processed/nice_gender_clean.csv"

# 아래 3개 브랜드는 지정된 brand_id를 반드시 사용합니다.
FIXED_BRAND_ID_BY_NAME = {
    "기아":   1,
    "현대":   2,
    "테슬라": 3,
}

ROMAN_NUMBER_REPLACEMENTS = (
    ("Ⅲ", "3"),
    ("III", "3"),
    ("Ⅱ", "2"),
    ("II", "2"),
)

# nice_age_clean.csv / nice_gender_clean.csv 쪽 모델명은 "더 뉴", "디 올뉴" 같은
# 세대/트림 접두어와 "(DL3)" 같은 세대 코드, "하이브리드" 접미어가 붙어 있어
# danawa_model_clean.csv(Car_Model 기준) 표기와 다릅니다.
# 접두어를 일괄로 잘라내면 "더 뉴 스타리아", "디 올 뉴 팰리세이드"처럼 danawa 쪽에도
# 접두어가 이름의 일부로 남아있는 모델(구세대·신세대를 별도 모델로 관리)까지
# 잘못 잘라내 오매칭이 나므로, 실제 두 CSV를 대조해 확인된 건들만 명시적으로
# 매핑합니다.
MODEL_NAME_ALIASES = {
    ("기아", "더 뉴쏘렌토 하이브리드(MQ4)"): "쏘렌토",
    ("기아", "더 뉴쏘렌토(MQ4)"): "쏘렌토",
    ("기아", "더 뉴스포티지"): "스포티지",
    ("기아", "더 뉴스포티지 하이브리드"): "스포티지",
    ("기아", "디 올뉴셀토스"): "셀토스",
    ("기아", "디 올뉴셀토스 하이브리드"): "셀토스",
    ("기아", "더 뉴모닝(JA)"): "모닝",
    ("기아", "더 뉴K5(DL3)"): "K5",
    ("기아", "더 뉴기아 레이"): "레이",
    ("기아", "더 뉴니로(SG2)"): "니로",
    ("기아", "더 뉴카니발 하이브리드(KA4)"): "카니발",
    ("현대", "더 뉴아반떼(CN7)"): "아반떼",
    ("현대", "디 올뉴코나"): "코나",
    ("현대", "더 뉴투싼"): "투싼",
    ("현대", "더 뉴투싼 하이브리드"): "투싼",
    ("현대", "디 올뉴싼타페 하이브리드"): "싼타페",
    ("현대", "디 올뉴그랜저 하이브리드"): "그랜저",
    ("현대", "디 올뉴그랜저"): "그랜저",
    ("현대", "디 올뉴팰리세이드 하이브리드"): "디 올 뉴 팰리세이드",
    ("현대", "더 뉴스타리아 하이브리드"): "더 뉴 스타리아",
    ("현대", "더 뉴아이오닉 5"): "아이오닉 5",
}

DB_CONFIG = {
    "host":    os.getenv("DB_HOST", "localhost"),
    "port":    int(os.getenv("DB_PORT", "3306")),
    "user":    os.getenv("DB_USER", "skn_ai"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "cardb"),
    "charset":  "utf8mb4",
    "cursorclass": pymysql.cursors.Cursor,
}


def read_csv_rows(file_path):
    """UTF-8 BOM이 있는 CSV도 안전하게 읽고, 컬럼명/값의 공백을 정리합니다."""
    with file_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return [
            {
                (key or "").strip(): (value or "").strip()
                for key, value in row.items()
            }
            for row in reader
        ]


def to_int(value):
    """'1,234'처럼 쉼표가 들어간 숫자도 int로 변환합니다."""
    return int(str(value).replace(",", "").strip())


def normalize_model_name(brand_name, model_name):
    """파일마다 모델명 표기가 다르므로 비교 전에 Car_Model 기준으로 통일합니다."""
    original = (model_name or "").strip()

    # 실데이터 대조로 확인된 표기 차이는 별도 매핑 사전을 우선 적용합니다.
    alias = MODEL_NAME_ALIASES.get((brand_name, original))
    if alias is not None:
        return alias

    model_name = original

    if brand_name == "테슬라" and model_name.startswith("모델 "):
        model_name = model_name.replace("모델 ", "Model ", 1)

    for roman_number, arabic_number in ROMAN_NUMBER_REPLACEMENTS:
        model_name = model_name.replace(roman_number, arabic_number)

    if brand_name == "기아" and model_name.startswith("더 뉴봉고3"):
        return "봉고 3"

    return model_name


def get_unique_brand_names_from_nice_age():
    """nice_age_clean.csv에 등장한 브랜드명을 중복 없이 읽습니다."""
    brand_names = []
    seen = set()

    for row in read_csv_rows(NICE_AGE_CSV):
        brand_name = row["브랜드명"]
        if brand_name not in seen:
            brand_names.append(brand_name)
            seen.add(brand_name)

    return brand_names


def insert_brands(cursor):
    """nice_age_clean.csv의 브랜드명을 Brand 테이블에 넣습니다."""
    cursor.execute("SELECT brand_id, TRIM(brand_name) FROM Brand")
    rows = cursor.fetchall()
    db_brand_id_by_name = {brand_name: brand_id for brand_id, brand_name in rows}
    db_brand_name_by_id = {brand_id: brand_name for brand_id, brand_name in rows}

    inserted = 0

    for brand_name, expected_brand_id in FIXED_BRAND_ID_BY_NAME.items():
        actual_brand_id = db_brand_id_by_name.get(brand_name)

        if actual_brand_id == expected_brand_id:
            continue

        if actual_brand_id is None:
            existing_name = db_brand_name_by_id.get(expected_brand_id)

            if existing_name is not None and existing_name != brand_name:
                raise ValueError(
                    f"Brand 테이블 확인 필요: brand_id={expected_brand_id}에는 "
                    f"{brand_name}이 들어가야 하는데 현재 값은 {existing_name}입니다."
                )

            cursor.execute(
                "INSERT INTO Brand (brand_id, brand_name) VALUES (%s, %s)",
                (expected_brand_id, brand_name),
            )
            db_brand_id_by_name[brand_name] = expected_brand_id
            db_brand_name_by_id[expected_brand_id] = brand_name
            inserted += 1
            continue

        if actual_brand_id != expected_brand_id:
            raise ValueError(
                f"Brand 테이블 확인 필요: {brand_name}의 brand_id가 "
                f"{expected_brand_id}이어야 하는데 현재 값은 {actual_brand_id}입니다."
            )

    next_brand_id = max([0, *db_brand_name_by_id.keys()]) + 1

    for brand_name in get_unique_brand_names_from_nice_age():
        if brand_name in db_brand_id_by_name:
            continue

        while next_brand_id in db_brand_name_by_id:
            next_brand_id += 1

        cursor.execute(
            "INSERT INTO Brand (brand_id, brand_name) VALUES (%s, %s)",
            (next_brand_id, brand_name),
        )
        db_brand_id_by_name[brand_name] = next_brand_id
        db_brand_name_by_id[next_brand_id] = brand_name
        next_brand_id += 1
        inserted += 1

    print("[Brand]", f"inserted={inserted}")
    return db_brand_id_by_name


def get_next_id(cursor, table_name, pk_column):
    cursor.execute(f"SELECT COALESCE(MAX({pk_column}), 0) + 1 FROM {table_name}")
    return cursor.fetchone()[0]


def load_existing_car_models(cursor):
    cursor.execute("SELECT model_id, brand_id, model_name FROM Car_Model")

    model_id_by_key = {}

    for model_id, brand_id, model_name in cursor.fetchall():
        model_id_by_key[(brand_id, model_name)] = model_id

    return model_id_by_key


def insert_car_models(cursor, brand_id_by_name):
    """danawa_model_clean.csv에서 브랜드/모델만 추출해 Car_Model에 넣습니다."""
    rows = read_csv_rows(DANAWA_MODEL_CSV)
    model_id_by_key = load_existing_car_models(cursor)
    next_model_id = get_next_id(cursor, "Car_Model", "model_id")

    inserted = 0
    skipped_unknown_brand = 0
    skipped_duplicate_model = 0

    for row in rows:
        brand_name = row["브랜드"]
        brand_id = brand_id_by_name.get(brand_name)

        if brand_id is None:
            skipped_unknown_brand += 1
            continue

        model_name = normalize_model_name(brand_name, row["모델"])

        # 중복 판단은 (brand_id, model_name) 단위로 합니다.
        # model_name만으로 판단하면 서로 다른 브랜드에 우연히 같은 모델명이
        # 있을 때 두 번째 브랜드의 모델이 통째로 유실됩니다.
        if (brand_id, model_name) in model_id_by_key:
            skipped_duplicate_model += 1
            continue

        cursor.execute(
            "INSERT INTO Car_Model (model_id, brand_id, model_name) VALUES (%s, %s, %s)",
            (next_model_id, brand_id, model_name),
        )

        model_id_by_key[(brand_id, model_name)] = next_model_id
        next_model_id += 1
        inserted += 1

    print(
        "[Car_Model]",
        f"inserted={inserted}",
        f"skipped_duplicate_model={skipped_duplicate_model}",
        f"skipped_unknown_brand={skipped_unknown_brand}",
    )

    return model_id_by_key


def insert_monthly_model_registrations(cursor, model_id_by_key, brand_id_by_name):
    """Monthly_Model_Registration에 데이터를 적재합니다."""
    rows = read_csv_rows(DANAWA_MODEL_CSV)
    next_reg_id = get_next_id(cursor, "Monthly_Model_Registration", "reg_id")

    cursor.execute(
        "SELECT model_id, brand_name, year, month, monthly_reg_count FROM Monthly_Model_Registration"
    )
    existing_rows = set(cursor.fetchall())

    inserted = 0
    skipped_no_model = 0
    skipped_existing = 0

    for row in rows:
        brand_name = row["브랜드"]
        brand_id = brand_id_by_name.get(brand_name)

        if brand_id is None:
            skipped_no_model += 1
            continue

        model_name = normalize_model_name(brand_name, row["모델"])
        model_id = model_id_by_key.get((brand_id, model_name))

        if model_id is None:
            skipped_no_model += 1
            continue

        year               = to_int(row["년"])
        month              = to_int(row["월"])
        monthly_reg_count  = to_int(row["판매량"])
        natural_row        = (model_id, brand_name, year, month, monthly_reg_count)

        if natural_row in existing_rows:
            skipped_existing += 1
            continue

        cursor.execute(
            """
            INSERT INTO Monthly_Model_Registration
                (reg_id, model_id, brand_name, year, month, monthly_reg_count)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (next_reg_id, model_id, brand_name, year, month, monthly_reg_count),
        )

        existing_rows.add(natural_row)
        next_reg_id += 1
        inserted += 1

    print(
        "[Monthly_Model_Registration]",
        f"inserted={inserted}",
        f"skipped_existing={skipped_existing}",
        f"skipped_no_model={skipped_no_model}",
    )


def insert_monthly_brand_registrations(cursor, brand_id_by_name):
    """danawa_brand_clean.csv를 읽어 Monthly_Brand_Registration에 적재합니다."""
    if not DANAWA_BRAND_CSV.exists():
        print(f"❌ 브랜드 판매량 CSV 파일이 존재하지 않습니다: {DANAWA_BRAND_CSV}")
        return

    rows = read_csv_rows(DANAWA_BRAND_CSV)

    cursor.execute(
        "SELECT year, month, brand_id, sales_count FROM Monthly_Brand_Registration"
    )
    existing_rows = set(cursor.fetchall())

    inserted = 0
    skipped_existing = 0
    skipped_unknown_brand = 0

    for row in rows:
        brand_name = row.get("브랜드") or row.get("brand_name")
        year_val   = row.get("년")    or row.get("year")
        month_val  = row.get("월")    or row.get("month")
        sales_val  = row.get("판매량") or row.get("sales_count")

        if not brand_name or not year_val or not month_val or not sales_val:
            continue

        brand_id = brand_id_by_name.get(brand_name)
        if brand_id is None:
            skipped_unknown_brand += 1
            continue

        year        = to_int(year_val)
        month       = to_int(month_val)
        sales_count = to_int(sales_val)
        natural_row = (year, month, brand_id, sales_count)

        if natural_row in existing_rows:
            skipped_existing += 1
            continue

        cursor.execute(
            "INSERT INTO Monthly_Brand_Registration (brand_id, year, month, sales_count) VALUES (%s, %s, %s, %s)",
            (brand_id, year, month, sales_count),
        )
        existing_rows.add(natural_row)
        inserted += 1

    print(
        "[Monthly_Brand_Registration]",
        f"inserted={inserted}",
        f"skipped_existing={skipped_existing}",
        f"skipped_unknown_brand={skipped_unknown_brand}",
    )


def insert_age_registrations(cursor, model_id_by_key, brand_id_by_name):
    """nice_age_clean.csv에서 데이터를 읽어 Age_Registration에 적재합니다."""
    rows = read_csv_rows(NICE_AGE_CSV)

    cursor.execute(
        "SELECT brand_id, model_id, age_group, gubun, ranking, age_reg_count FROM Age_Registration"
    )
    existing_rows = set(cursor.fetchall())

    inserted = 0
    skipped_unsupported_type = 0
    skipped_unknown_brand = 0
    skipped_no_model = 0
    skipped_existing = 0

    for row in rows:
        raw_model_name = row["모델명"]
        gubun          = row["타입"]
        brand_name     = row["브랜드명"]
        brand_id       = brand_id_by_name.get(brand_name)

        if brand_id is None:
            skipped_unknown_brand += 1
            continue

        if raw_model_name == "-":
            gubun    = "브랜드"
            model_id = None
        elif gubun == "모델":
            model_name = normalize_model_name(brand_name, raw_model_name)
            model_id   = model_id_by_key.get((brand_id, model_name))

            if model_id is None:
                skipped_no_model += 1
                continue
        else:
            skipped_unsupported_type += 1
            continue

        age_group     = row["구분"]
        ranking       = to_int(row["순위"])
        age_reg_count = to_int(row["등록량"])
        natural_row   = (brand_id, model_id, age_group, gubun, ranking, age_reg_count)

        if natural_row in existing_rows:
            skipped_existing += 1
            continue

        cursor.execute(
            """
            INSERT INTO Age_Registration
                (brand_id, model_id, age_group, gubun, ranking, age_reg_count)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            natural_row,
        )

        existing_rows.add(natural_row)
        inserted += 1

    print(
        "[Age_Registration]",
        f"inserted={inserted}",
        f"skipped_existing={skipped_existing}",
        f"skipped_unsupported_type={skipped_unsupported_type}",
        f"skipped_unknown_brand={skipped_unknown_brand}",
        f"skipped_no_model={skipped_no_model}",
    )


def insert_gender_registrations(cursor, model_id_by_key, brand_id_by_name):
    """nice_gender_clean.csv에서 데이터를 읽어 Gender_Registration에 적재합니다."""
    rows = read_csv_rows(NICE_GENDER_CSV)
    next_gender_reg_id = get_next_id(cursor, "Gender_Registration", "gender_reg_id")

    cursor.execute(
        "SELECT brand_id, model_id, gender, gubun, ranking, gender_reg_count FROM Gender_Registration"
    )
    existing_rows = set(cursor.fetchall())

    inserted = 0
    skipped_unsupported_type = 0
    skipped_unknown_brand = 0
    skipped_no_model = 0
    skipped_existing = 0

    for row in rows:
        raw_model_name = row["모델명"]
        gubun          = row["타입"]
        brand_name     = row["브랜드명"]
        brand_id       = brand_id_by_name.get(brand_name)

        if brand_id is None:
            skipped_unknown_brand += 1
            continue

        if raw_model_name == "-":
            gubun    = "브랜드"
            model_id = None
        elif gubun == "모델":
            model_name = normalize_model_name(brand_name, raw_model_name)
            model_id   = model_id_by_key.get((brand_id, model_name))

            if model_id is None:
                skipped_no_model += 1
                continue
        else:
            skipped_unsupported_type += 1
            continue

        gender            = row["구분"]
        ranking           = to_int(row["순위"])
        gender_reg_count  = to_int(row["등록량"])
        natural_row = (brand_id, model_id, gender, gubun, ranking, gender_reg_count)

        if natural_row in existing_rows:
            skipped_existing += 1
            continue

        cursor.execute(
            """
            INSERT INTO Gender_Registration
            (gender_reg_id, brand_id, model_id, gender, gubun, ranking, gender_reg_count)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (next_gender_reg_id, brand_id, model_id, gender, gubun, ranking, gender_reg_count),
        )

        existing_rows.add(natural_row)
        next_gender_reg_id += 1
        inserted += 1

    print(
        "[Gender_Registration]",
        f"inserted={inserted}",
        f"skipped_existing={skipped_existing}",
        f"skipped_unsupported_type={skipped_unsupported_type}",
        f"skipped_unknown_brand={skipped_unknown_brand}",
        f"skipped_no_model={skipped_no_model}",
    )


def main():
    connection = pymysql.connect(**DB_CONFIG)
    cursor = None

    try:
        cursor = connection.cursor()

        brand_id_by_name = insert_brands(cursor)
        model_id_by_key  = insert_car_models(cursor, brand_id_by_name)

        insert_monthly_model_registrations(cursor, model_id_by_key, brand_id_by_name)
        insert_monthly_brand_registrations(cursor, brand_id_by_name)

        insert_age_registrations(cursor, model_id_by_key, brand_id_by_name)
        insert_gender_registrations(cursor, model_id_by_key, brand_id_by_name)

        connection.commit()
        print("CSV 데이터 삽입이 완료되었습니다.")

    except Exception as e:
        connection.rollback()
        print(f"[ERROR] 오류가 발생하여 작업을 롤백했습니다: {e}")
        raise

    finally:
        if cursor is not None:
            cursor.close()
        connection.close()


if __name__ == "__main__":
    main()
