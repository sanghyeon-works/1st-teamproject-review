<div align="center">

# 🔍 AutoStats 코드 리뷰 & 리팩터링

### SKN33 1차 팀 프로젝트 복습 저장소

국내 자동차 판매/등록 분석 대시보드 **AutoStats**를 코드 리뷰하고,<br/>
발견한 문제를 하나씩 고쳐 나가며 정리하는 저장소입니다.

<br/>

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-4479A1?style=for-the-badge&logo=mysql&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)

</div>

---

## 📌 저장소 소개

| 항목 | 내용 |
| --- | --- |
| 원본 프로젝트 | [yoonjihwan402/SKN33-1st-5Team](https://github.com/yoonjihwan402/SKN33-1st-5Team) |
| 이 저장소의 목적 | 원본 코드를 리뷰하고 보안·구조·DB 설계·문서 측면의 문제를 수정 |
| 기준 시점 | 원본 `main` 브랜치 코드를 그대로 가져온 첫 커밋 (`95c6769`) |
| 코드 위치 | `SKN33-1st-5Team/` |

> 원본 프로젝트의 기능 설명, ERD, 시연 화면, 팀원 회고는 [원본 README](https://github.com/yoonjihwan402/SKN33-1st-5Team#readme)를 참고하세요.

## 🚗 원본 프로젝트 요약

현대 · 기아 · 테슬라의 판매/등록 데이터를 크롤링 → 전처리(CSV) → MySQL 적재 → Streamlit 시각화까지 연결한 end-to-end 프로젝트입니다.

| 구분 | 화면 | 설명 |
| --- | --- | --- |
| 메인 | `app.py` | 대시보드 소개 및 메뉴 카드 |
| 브랜드 | `pages/brand_annual.py` · `brand_monthly.py` · `brand_top10.py` | 연도별 / 월별 / TOP 10 |
| 성별 | `pages/gender_brand.py` · `gender_model.py` | 성별 브랜드·모델 순위 |
| 연령대 | `pages/age_brand.py` · `age_model.py` | 연령대별 브랜드·모델 순위 |
| FAQ | `pages/faq.py` | 브랜드별 FAQ 키워드 검색 |

데이터 출처: 다나와 자동차(월별 판매량), NICE 블루마크(성별·연령대 등록 순위), 현대·기아·테슬라 공식 FAQ

---

## 🧪 코드 리뷰 결과

원본 코드를 읽고 찾은 개선 대상입니다. 수정이 끝나면 상태를 ✅로 바꾸고 [변경 이력](#-변경-이력)에 기록합니다.

**상태:** ⬜ 예정 · 🔄 진행 중 · ✅ 완료

### 1. 보안 / 설정

| # | 우선순위 | 위치 | 문제 | 개선 방향 | 상태 |
| --- | --- | --- | --- | --- | --- |
| S-1 | 🔴 높음 | `database/query.py`, `db_connection.py`, `insert_car_data.py` | DB 계정·비밀번호(`1234`)가 코드에 하드코딩됨 | `.env` + 환경변수로 분리, `.env.example` 제공 | ⬜ |
| S-2 | 🔴 높음 | 저장소 루트 | 원본에 있던 `.gitignore`가 빠져 있음 | `.gitignore` 추가 (`.env`, `.venv`, `__pycache__` 등) | ⬜ |
| S-3 | 🟡 중간 | DB 설정 4곳 | 설정값이 파일마다 중복되고 방식도 제각각 (`insert_faq_data.py`만 `os.getenv` 사용) | 공통 설정 모듈 하나로 통합 | ⬜ |

### 2. 코드 구조

| # | 우선순위 | 위치 | 문제 | 개선 방향 | 상태 |
| --- | --- | --- | --- | --- | --- |
| C-1 | 🔴 높음 | `database/` | DB 드라이버 혼용: `db_connection.py`는 `pymysql`, 나머지는 `mysql.connector` | 드라이버 하나로 통일 | ⬜ |
| C-2 | 🔴 높음 | `requirements.txt` | 실제로 쓰는 `mysql-connector-python`이 빠져 있음 (README에서 따로 설치하라고 안내) | 의존성 목록 정리, 버전 고정 | ⬜ |
| C-3 | 🟡 중간 | `pages/*.py` | 페이지마다 `sys.path.append(...)`로 import 경로를 맞춤 | 패키지 구조(`__init__.py`)로 정리 | ⬜ |
| C-4 | 🟡 중간 | `database/query.py` | 조회 함수마다 DB 연결을 새로 열고 닫음 | `st.cache_resource` 등으로 연결 재사용 | ⬜ |
| C-5 | 🟡 중간 | `pages/brand_annual.py` | 연도 목록이 `[2024, 2025, 2026]`으로 고정 | DB에서 연도 목록 조회 | ⬜ |
| C-6 | 🟢 낮음 | `crawl_faq/*.py`, `crawl_data/crawlers.py` | 맨 `except:` / `except Exception: pass`로 오류를 삼킴 | 예외 종류 명시, 로깅 추가 | ⬜ |
| C-7 | 🟢 낮음 | `pages/faq.py` | 디버그용 주석 코드가 남아 있음 | 정리 | ⬜ |

### 3. DB 설계

| # | 우선순위 | 위치 | 문제 | 개선 방향 | 상태 |
| --- | --- | --- | --- | --- | --- |
| D-1 | 🟡 중간 | `Monthly_Model_Registration` | `brand_name`을 문자열로 중복 저장 (`model_id → Car_Model → Brand`로 조회 가능) | 컬럼 제거 후 JOIN으로 조회 | ⬜ |
| D-2 | 🟡 중간 | 월별 테이블 | `(model_id, year, month)` 등에 UNIQUE 제약이 없어 재적재 시 중복 가능 | UNIQUE 제약 / 인덱스 추가 | ⬜ |
| D-3 | 🟢 낮음 | `reg_id`, `gender_reg_id` | 다른 테이블과 달리 `AUTO_INCREMENT`가 아님 | PK 생성 방식 통일 | ⬜ |
| D-4 | 🟢 낮음 | `sql/db_setting.sql` | `CREATE USER` 없이 `GRANT`만 있어 계정이 없으면 실패 | 계정 생성 구문 추가 | ⬜ |

### 4. 문서

| # | 우선순위 | 위치 | 문제 | 개선 방향 | 상태 |
| --- | --- | --- | --- | --- | --- |
| R-1 | 🟡 중간 | 원본 README "실행 방법 3단계" | 실행할 SQL 파일 목록이 비어 있음 | 실행 순서 명시 (아래 반영) | ✅ |
| R-2 | 🟢 낮음 | 원본 README "프로젝트 구조" | 실제로 없는 `docs/` 폴더, `_registration_sql` 오타 | 실제 구조로 수정 (아래 반영) | ✅ |

> 위 목록은 1차 리뷰 결과이며, 리뷰를 진행하면서 추가·수정될 수 있습니다.

---

## 📝 변경 이력

| 날짜 | 항목 | 변경 내용 | 관련 파일 |
| --- | --- | --- | --- |
| 2026-12-19 | 초기 | 원본 `main` 코드 가져오기, 리뷰 README 작성 | `README.md` |
| | | | |

---

## 🚀 실행 방법

> 원본 코드 기준입니다. 리팩터링으로 바뀌는 부분은 수정 후 갱신합니다.

### 1. 가상환경 및 패키지 설치

```bash
cd SKN33-1st-5Team
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install mysql-connector-python   # requirements.txt에 누락 (C-2)
```

### 2. MySQL 계정 / DB 생성

`sql/db_setting.sql`은 계정이 이미 있다고 가정합니다. 계정이 없다면 먼저 만듭니다.

```sql
CREATE USER 'skn_ai'@'%' IDENTIFIED BY '1234';   -- 비밀번호는 원하는 값으로 변경
```

이후 아래 순서로 실행합니다.

```text
1) sql/db_setting.sql    -- cardb 생성 및 권한 부여
2) sql/create_table.sql  -- 테이블 생성 (cardb 선택 후 실행)
```

### 3. CSV 데이터 적재

```bash
python database/insert_car_data.py   # 브랜드·모델·월별·성별·연령대 통계
python database/insert_faq_data.py   # FAQ
```

### 4. Streamlit 실행

```bash
streamlit run app.py
```

---

## 🗂 프로젝트 구조

```text
1st-teamproject-review/
├── README.md                    # 이 문서 (리뷰 기록)
└── SKN33-1st-5Team/             # 원본 코드
    ├── app.py                   # 메인 화면
    ├── sidebar_utils.py         # 사이드바 / 페이지 이동
    ├── requirements.txt
    ├── crawl_data/              # 다나와·NICE 크롤링 및 전처리
    ├── crawl_faq/               # 현대·기아·테슬라 FAQ 크롤링
    ├── data/processed/          # 정제된 판매/등록 CSV
    ├── faq_data/processed/      # 정제된 FAQ CSV
    ├── database/
    │   ├── db_connection.py     # pymysql 연결 (sql/sample_query.py에서 사용)
    │   ├── query.py             # 화면별 조회 함수 (mysql.connector)
    │   ├── insert_car_data.py   # 통계 데이터 적재
    │   └── insert_faq_data.py   # FAQ 적재
    ├── pages/                   # Streamlit 분석 화면 8개
    └── sql/
        ├── db_setting.sql
        ├── create_table.sql
        ├── sample_query.py
        ├── _brand.sql
        ├── _gender.sql
        └── _registration.sql
```

## 🗄 DB 테이블 (원본 `sql/create_table.sql` 기준)

| 테이블 | 설명 |
| --- | --- |
| `Brand` | 브랜드 기준 정보 |
| `Car_Model` | 브랜드별 차량 모델 |
| `Monthly_Model_Registration` | 월별·모델별 판매량 |
| `Monthly_Brand_Registration` | 월별·브랜드별 판매량 |
| `Age_Registration` | 연령대별 브랜드/모델 순위 |
| `Gender_Registration` | 성별 브랜드/모델 순위 |
| `FAQ` | 크롤링한 FAQ |

---

## 🙌 Credits

원본 프로젝트: **SKN33 1차 5팀** — 윤지환, 김혜진, 이양원, 주상현, 허유나

이 저장소는 위 프로젝트를 학습 목적으로 복습·리뷰한 것입니다.
