# 📋 코드 리뷰 & 수정 내역

> SKN33-1st-5Team 프로젝트 전체 코드 리뷰 및 수정 이력

---

## 🔴 심각 (즉시 수정 필요)

### 1. DB 비밀번호 하드코딩 → .env 분리

| 파일 | 문제 | 수정 |
|------|------|------|
| `database/db_connection.py` | `password='1234'` 하드코딩 | ✅ `.env` + `DB_PASSWORD` 환경변수로 교체, fallback `""` |
| `database/query.py` | `"password": "1234"` 하드코딩 | ✅ `.env` + `DB_PASSWORD` 환경변수로 교체, fallback `""` |
| `database/insert_car_data.py` | `"password": "1234"` 하드코딩 | ✅ `.env` + `DB_PASSWORD` 환경변수로 교체, fallback `""` |
| `database/insert_faq_data.py` | `"password": "1234"` 하드코딩 | ✅ `.env` + `DB_PASSWORD` 환경변수로 교체, fallback `""` |

> fallback을 `"1234"` → `""` 로 변경하여 `.env` 미설정 시 연결 실패를 유도합니다.

**수정 방법:**
```bash
cp .env.example .env
# .env 파일에서 DB_PASSWORD=실제비밀번호 로 수정
```

---

### 2. DB 라이브러리 불일치 → pymysql로 통일

| 파일 | 문제 | 수정 |
|------|------|------|
| `database/db_connection.py` | `pymysql` 사용 | ✅ pymysql 유지 |
| `database/query.py` | `mysql.connector` 사용 | ✅ pymysql으로 교체 |
| `database/insert_car_data.py` | `mysql.connector` 사용 | ✅ pymysql으로 교체 |
| `database/insert_faq_data.py` | `mysql.connector` 사용 | ✅ pymysql으로 교체 |

- `requirements.txt`에 `pymysql`만 있으므로 pymysql로 통일

---

### 3. `.gitignore`에 `.env` 미포함

| 파일 | 문제 | 수정 |
|------|------|------|
| `.gitignore` | `.env` 파일이 제외 목록에 없음 | ✅ `.env` 추가 |

---

### 4. `sql/sample_query.py` — 실행 불가 오류 3종

| 문제 | 내용 | 수정 |
|------|------|------|
| `rows` 변수 미정의 | `fetch_age_ranking()`에서 정의 없이 `pd.DataFrame(rows, ...)` 호출 | ✅ 별도 SQL 및 cursor로 정상 조회하도록 재작성 |
| 미정의 함수 2개 호출 | `__main__`에서 `fetch_gender_model_ranking()`, `fetch_brand_market_share()` 호출하지만 함수 정의 없음 | ✅ 두 함수 모두 신규 작성 |
| 잘못된 테이블명 | `fetch_monthly_sales_trend()`에서 `FROM Monthly_Registration` 조회 (존재하지 않는 테이블) | ✅ `FROM Monthly_Model_Registration` 으로 수정 |

---

## 🟠 중간 (기능 오류 가능)

### 5. `create_table.sql` - DROP 구문 주석 처리

| 파일 | 문제 | 수정 |
|------|------|------|
| `sql/create_table.sql` | DROP TABLE 구문이 전부 주석(`#`)으로 막혀있음 | ✅ 주석 해제 및 `FOREIGN_KEY_CHECKS` 로직 추가 |

```sql
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS FAQ;
-- ... 나머지 테이블 ...
SET FOREIGN_KEY_CHECKS = 1;
```

---

### 6. `pages/brand_annual.py` — 연도 하드코딩

| 파일 | 문제 | 수정 |
|------|------|------|
| `pages/brand_annual.py` | `YEARS = [2024, 2025, 2026]` 하드코딩 | ✅ `get_available_years()` 함수로 DB 동적 조회 |

---

### 7. `pages/brand_monthly.py` — 연도 하드코딩

| 파일 | 문제 | 수정 |
|------|------|------|
| `pages/brand_monthly.py` | `[PLACEHOLDER, 2026, 2025, 2024]` 하드코딩 | ✅ `get_available_years()` 함수로 DB 동적 조회, `brand_annual.py`와 방식 통일 |

---

### 8. `database/query.py` - DB 연결 방식 비효율

| 파일 | 문제 | 수정 |
|------|------|------|
| `database/query.py` | 함수 호출마다 새로운 DB 연결을 생성·종료 반복 | ✅ `with get_connection() as conn` 패턴으로 정리 |

---

### 9. `database/insert_car_data.py` — except 블록 에러 메시지 누락

| 파일 | 문제 | 수정 |
|------|------|------|
| `database/insert_car_data.py` | `except Exception:` — `as e` 없어 어떤 오류인지 알 수 없음 | ✅ `except Exception as e: print(f"[ERROR] ... {e}")` 로 수정 |

---

### 10. `database/insert_faq_data.py` — 환경변수 키명 불일치

| 파일 | 문제 | 수정 |
|------|------|------|
| `database/insert_faq_data.py` | `MYSQL_HOST`, `MYSQL_PASSWORD` 등 사용 | ✅ `DB_HOST`, `DB_PASSWORD` 등으로 `.env.example`과 통일 |

- `.env.example`은 `DB_` 접두어를 사용하므로, 모든 파일을 `DB_` 접두어로 통일

---

### 11. `sql/db_setting.sql` — `CREATE USER` 없이 `GRANT`만 존재

| 파일 | 문제 | 수정 |
|------|------|------|
| `sql/db_setting.sql` | MySQL 8.0 이상에서 계정이 없으면 `GRANT` 실패 | ✅ `CREATE USER IF NOT EXISTS` 추가 |

```sql
CREATE USER IF NOT EXISTS 'skn_ai'@'%' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON cardb.* TO 'skn_ai'@'%';
FLUSH PRIVILEGES;
```

---

### 12. `crawl_faq/run_faq_crawler.py` — 현대/기아에만 `대분류` 컬럼 추가 (의도 불명확)

| 파일 | 문제 | 수정 |
|------|------|------|
| `crawl_faq/run_faq_crawler.py` | 현대·기아에만 빈 `대분류` 컬럼 삽입, 테슬라는 이미 포함 — 브랜드마다 처리가 달라 혼란 유발 | ✅ `ensure_columns()` 함수로 통일 처리. 전체 컬럼 순서(`브랜드, 대분류, 카테고리, 질문, 답변`) 보장 |

---

### 13. `crawl_data/preprocessor.py` — 영문 브랜드명 필터 오동작

| 파일 | 문제 | 수정 |
|------|------|------|
| `crawl_data/preprocessor.py` | `target_brands`에 `'Tesla'`, `'Hyundai'`, `'Kia'` 포함 — 다나와 데이터는 한글만 수집되어 의미 없음 | ✅ 한글명(`현대`, `기아`, `테슬라`)만 남기고 영문 제거 |

---

### 14. `crawl_data/crawlers.py` — 크롤 종료 월 하드코딩

| 파일 | 문제 | 수정 |
|------|------|------|
| `crawl_data/crawlers.py` | `if year == 2026 and month > 5: break` — 연도/월이 코드에 하드코딩 | ✅ `datetime.date.today()` 기준으로 동적 처리, `_build_target_months()` 함수로 분리 |

```python
# 수정 전
if year == 2026 and month > 5: break

# 수정 후
today = date.today()
if year == today.year and month > today.month: break
```

---

## 🟡 낮음 (정리 권장)

### 15. `app.py` — 태그 글자 잘림

| 위치 | 문제 | 수정 |
|------|------|------|
| 성별 분석 카드 | `<span>선호 모</span>` → 글자 잘림 | ✅ `선호 모델`로 수정 |
| 연령별 분석 카드 | `모 순위를 세대별로` → 글자 잘림 | ✅ `모델 순위를 세대별로`로 수정 |

---

### 16. `pages/brand_annual.py` — `load_all_years()` 내부 DB 연결 중복

| 파일 | 문제 | 수정 |
|------|------|------|
| `pages/brand_annual.py` | `query.py`의 `get_connection()` 대신 내부에 pymysql 연결 코드 중복 작성 | ✅ `query.py`에 `get_available_years()` 함수 신규 추가 후 import하여 사용 |

---

### 17. `sql/db_setting.sql` — MySQL 비표준 주석 (`#`)

| 파일 | 문제 | 수정 |
|------|------|------|
| `sql/db_setting.sql` | `#` 주석은 일부 MySQL 클라이언트에서 오류 | ✅ 전체 `--` 주석으로 통일 |

---

### 18. CRLF/LF 줄바꿈 혼재

| 파일 | 문제 | 수정 |
|------|------|------|
| 프로젝트 전체 | 수정 파일(LF)과 기존 파일(CRLF) 혼재 | ✅ `.gitattributes` 파일 신규 추가 (`* text=auto eol=lf`) |

---

### 19. `@st.cache_data` TTL 미설정

| 파일 | 문제 | 수정 |
|------|------|------|
| `pages/brand_annual.py`, `pages/brand_monthly.py` | `@st.cache_data` TTL 미설정으로 앱 재시작 전까지 캐시 유지 | ✅ `@st.cache_data(ttl=600)` 으로 10분 만료 설정 |

---

### 20. `.env.example` — `DB_PORT` 누락

| 파일 | 문제 | 수정 |
|------|------|------|
| `.env.example` | `DB_PORT` 항목이 없어 포트 변경 시 설정 방법 불명확 | ✅ `DB_PORT=3306` 항목 추가 |

---

## ✅ 수정 완료 파일 목록

| 파일 | 수정 내용 |
|------|-----------|
| `sql/create_table.sql` | DROP 구문 주석 해제, `FOREIGN_KEY_CHECKS` 추가 |
| `sql/db_setting.sql` | `CREATE USER IF NOT EXISTS` 추가, `#` → `--` 주석 통일 |
| `sql/sample_query.py` | `rows` 미정의 수정, 미정의 함수 2개 신규 작성, 잘못된 테이블명 수정 |
| `database/db_connection.py` | pymysql 유지, `.env` 연동, fallback 패스워드 `""` 변경 |
| `database/query.py` | mysql.connector → pymysql 교체, `.env` 연동, fallback 패스워드 `""` 변경, `get_available_years()` 신규 추가 |
| `database/insert_car_data.py` | mysql.connector → pymysql 교체, `.env` 연동 (`DB_` 접두어), fallback `""`, except 에러 출력 추가 |
| `database/insert_faq_data.py` | mysql.connector → pymysql 교체, `MYSQL_` → `DB_` 환경변수 키명 통일, fallback `""` |
| `pages/brand_annual.py` | 연도 동적 조회 (`get_available_years()`), 내부 DB 연결 제거, `cache_data(ttl=600)` 추가 |
| `pages/brand_monthly.py` | 연도 하드코딩 → `get_available_years()` 동적 조회, `cache_data(ttl=600)` 추가 |
| `crawl_data/crawlers.py` | 종료 월 하드코딩 → `_build_target_months()` 함수로 현재 날짜 기준 동적 처리 |
| `crawl_data/preprocessor.py` | 영문 브랜드명 필터(`Tesla`, `Hyundai`, `Kia`) 제거 |
| `crawl_faq/run_faq_crawler.py` | `ensure_columns()` 함수 추가, 브랜드별 컬럼 구조 통일 |
| `app.py` | 성별·연령별 카드 글자 잘림 수정 |
| `requirements.txt` | `python-dotenv` 추가 |
| `.gitignore` | `.env`, `__pycache__`, `venv` 등 추가 |
| `.gitattributes` | 신규 생성 (`* text=auto eol=lf`로 CRLF/LF 통일) |
| `.env.example` | 신규 생성 (DB 설정 템플릿), `DB_PORT` 항목 추가 |

---

## 🚀 실행 순서 가이드

### 처음 세팅할 때
```bash
# 1. 패키지 설치
pip install -r requirements.txt

# 2. .env 파일 생성
cp .env.example .env
# .env 파일을 열어 DB_PASSWORD=실제비밀번호 로 수정

# 3. MySQL에서 DB 초기화 (root 계정으로 실행)
# source sql/db_setting.sql    ← DB/계정 생성 (db_setting.sql 내 비밀번호도 수정 필요)
# source sql/create_table.sql  ← 테이블 생성

# 4. 데이터 삽입
python database/insert_car_data.py
python database/insert_faq_data.py

# 5. 앱 실행
streamlit run app.py
```

### 테이블 초기화 후 재시작할 때
```bash
# MySQL에서만 실행 (데이터 전부 삭제됨 주의!)
source sql/create_table.sql

# 데이터 재삽입
python database/insert_car_data.py
python database/insert_faq_data.py
```

### 크롤러 재실행할 때
```bash
# 자동차 판매 데이터 크롤링
cd crawl_data
python run_crawler.py

# FAQ 데이터 크롤링
cd crawl_faq
python run_faq_crawler.py
```

---

## 💡 추가 개선 아이디어 (선택)

- [ ] DB 연결 실패 시 Streamlit 화면에 친절한 안내 메시지 표시
- [ ] FAQ 페이지 페이지네이션 추가 (현재 30개 limit 고정)
- [ ] 연도 선택 범위를 사이드바에서도 조절 가능하도록 추가
- [ ] DB 연결 풀(Connection Pool) 도입으로 성능 개선

---

## 🔴 3차 검토 수정 사항

### 21. `sql/_brand.sql` / `sql/_registration.sql` / `sql/_gender.sql` — 존재하지 않는 테이블 `Monthly_Registration` 참조

| 파일 | 문제 | 수정 |
|------|------|------|
| `sql/_brand.sql` | `FROM Monthly_Registration` (116곳) | ✅ `FROM Monthly_Model_Registration` 으로 전체 교체 |
| `sql/_registration.sql` | `FROM Monthly_Registration` (24곳) | ✅ `FROM Monthly_Model_Registration` 으로 전체 교체 |
| `sql/_gender.sql` | `FROM Monthly_Registration` (8곳) | ✅ `FROM Monthly_Model_Registration` 으로 전체 교체 |

> `Monthly_Registration`은 `create_table.sql` 스키마에 존재하지 않는 테이블명으로, 실행 시 전부 오류가 발생했습니다.  
> 실제 테이블인 `Monthly_Model_Registration`으로 교체했으며, 필요한 컬럼(`model_id`, `monthly_reg_count`, `year`, `month`)이 모두 해당 테이블에 존재하므로 별도 테이블 추가 없이 완전히 동작합니다.

---

## 🔴 4차 검토 수정 사항

### 22. `database/insert_car_data.py` — 모델 중복 체크가 브랜드 구분 없이 이름만 봄

| 파일 | 문제 | 수정 |
|------|------|------|
| `database/insert_car_data.py` | `load_existing_car_models`/`insert_car_models`가 브랜드 무관 전역 `model_names` set으로 중복 판단 → 서로 다른 브랜드에 같은 모델명이 있으면 두 번째 브랜드 모델이 유실됨 | ✅ 중복 판단 키를 `(brand_id, model_name)`으로 통일 (`model_id_by_key` 하나만 사용) |

### 23. `pages/brand_monthly.py` — 모델 멀티셀렉트 라벨이 브랜드 구분 없음

| 파일 | 문제 | 수정 |
|------|------|------|
| `pages/brand_monthly.py` | `label = m["model_name"]`로만 라벨링 → 여러 브랜드 선택 시 동일 모델명이 있으면 `model_id_map`이 덮어써지고 목록에 구분 안 되는 중복 라벨 발생 | ✅ `label = f"{brand_name} - {m['model_name']}"`로 변경 |

### 24. `pages/gender_model.py` / `pages/age_model.py` — TOP 10 dedup 후 결과 부족 가능

| 파일 | 문제 | 수정 |
|------|------|------|
| `pages/gender_model.py`, `pages/age_model.py` | DB에서 `LIMIT 10`으로만 가져온 뒤 `groupby(...).max()`로 중복 제거 → 중복 제거 후 10개 미만이 나올 수 있는데 화면은 "TOP 10"으로 고정 표기 | ✅ DB에서 `limit=30`으로 넉넉히 가져온 뒤 dedup → `head(10)`으로 최종 상위 10개만 표시 |

### 25. `database/query.py` — `db_connection.py`와 `get_connection()` 중복 정의

| 파일 | 문제 | 수정 |
|------|------|------|
| `database/query.py` | `db_connection.py`와 동일한 `get_connection()`을 독립적으로 재정의 → 한쪽만 수정 시 코드 분기 위험 | ✅ `db_connection.get_connection()`을 import해서 재사용. 단, 그쪽은 실패 시 `None`을 반환하므로 `query.py`의 `get_connection()`은 `None`일 때 `ConnectionError`를 발생시키도록 래핑하여 페이지의 `except Exception` 처리(오류 메시지 표시)가 그대로 동작하도록 유지 |

### 26. `README.md` — 실제 코드와 다른 `mysql-connector-python` 설치 안내

| 파일 | 문제 | 수정 |
|------|------|------|
| `README.md` | `pip install mysql-connector-python` 안내 + "query.py 등이 mysql.connector 사용" 설명이 남아있었으나, 실제 코드는 전부 `pymysql`로 통일됨(2차 검토에서 이미 교체됨) | ✅ 설치 안내를 `pip install -r requirements.txt`만 남기고, `pymysql` 통일 사실을 명시하도록 수정 |

### 27. 루트에 남아있던 빈 디렉토리 정리

| 위치 | 문제 | 수정 |
|------|------|------|
| `{database,pages,sql,crawl_data,crawl_faq,data/processed,faq_data/processed}` | 브레이스 확장이 안 되는 셸에서 `mkdir -p {a,b,c}` 류 명령을 실행한 흔적으로 보이는, 이름 그대로의 빈 디렉토리가 리포 루트에 남아있었음 (코드에서 미사용) | ✅ 디렉토리 삭제 |

---

## 🔴 5차 검토 수정 사항 (전체 파일 상세 리뷰)

### 28. `database/db_connection.py` — `DB_PORT` 환경변수 미반영

| 파일 | 문제 | 수정 |
|------|------|------|
| `database/db_connection.py` | `insert_car_data.py`/`insert_faq_data.py`는 `port=int(os.getenv("DB_PORT", "3306"))`를 쓰지만, Streamlit 전체 페이지와 `query.py`가 의존하는 `get_connection()`에는 `port` 파라미터가 없어 `.env`의 `DB_PORT`를 바꿔도 무시됨 | ✅ `pymysql.connect(...)` 호출에 `port=int(os.getenv("DB_PORT", "3306"))` 추가 |

### 29. `database/query.py` — `with get_connection() as conn:` 커넥션 누수

| 파일 | 문제 | 수정 |
|------|------|------|
| `database/query.py` | pymysql의 `Connection.__exit__`는 DB-API 표준과 달리 커넥션을 close()하지 않고 커밋/롤백만 수행함. 매 쿼리 함수 호출마다 새 커넥션을 열지만 실제로 닫히지 않아 연결이 누적, `max_connections` 초과로 이어질 수 있음 | ✅ `get_connection()`을 `@contextmanager`로 재구현해 `finally: conn.close()`를 명시적으로 호출하도록 변경. 14개 조회 함수의 `with get_connection() as conn:` 호출부는 그대로 재사용 |

### 30. `pages/brand_annual.py` — `tickvals`/`ticktext` 정렬 불일치 위험

| 파일 | 문제 | 수정 |
|------|------|------|
| `pages/brand_annual.py` | `tickvals=df["연도"].unique().tolist()`는 데이터 등장 순서, `ticktext`는 `sorted()` 적용 순서라 서로 다른 기준으로 매핑됨. 데이터 적재 순서가 바뀌면 x축 라벨이 실제 연도와 어긋날 수 있음 | ✅ `tickvals`도 동일하게 `sorted(df["연도"].unique().tolist())`로 변경 |

### 31. `sql/sample_query.py` — 문서 문구와 실제 쿼리 불일치

| 파일 | 문제 | 수정 |
|------|------|------|
| `sql/sample_query.py` | `fetch_gender_model_ranking()`의 docstring/출력 메시지는 "TOP 5"이지만 실제 SQL은 `LIMIT 10` | ✅ docstring과 출력 메시지를 "TOP 10"으로 수정 |

### 32. `crawl_data/crawlers.py` — 예외 발생 시 `driver.quit()` 누락 가능

| 파일 | 문제 | 수정 |
|------|------|------|
| `crawl_data/crawlers.py` | `get_danawa_brand_sales`, `get_danawa_model_top10`, `get_nice_demographics` 모두 개별 행/월 단위만 try/except로 감싸고 있어, `driver.get()` 자체가 실패하는 등 루프 바깥에서 예외가 나면 `driver.quit()`을 타지 못해 크롬 프로세스가 남을 수 있음 | ✅ 세 함수 모두 본문을 `try/finally`로 감싸 `driver.quit()`이 항상 호출되도록 수정 |

### 33. `database/insert_faq_data.py` — 죽은 코드 정리

| 파일 | 문제 | 수정 |
|------|------|------|
| `database/insert_faq_data.py` | `category`는 이미 `"기타"`로 폴백되어 항상 truthy인데 `values.append(category or None)`으로 작성되어 있어 `or None`이 실행될 일이 없는 죽은 코드였음 (FAQ.category가 NOT NULL이라 실제 버그는 아님) | ✅ `values.append(category)`로 단순화 |

### 34. `app.py` — CSS keyframes 암묵적 의존성

| 파일 | 문제 | 수정 |
|------|------|------|
| `app.py` | `.hero-glow-r`/`.hero-glow-l`이 사용하는 `auroraFloat1`/`auroraFloat2` keyframes가 `app.py` 자체에는 없고 `sidebar_utils.py`의 `SIDEBAR_CSS`에만 정의되어 있음. 현재는 `render_sidebar()`가 먼저 호출되어 우연히 동작하지만, 호출 순서가 바뀌면 애니메이션이 조용히 깨질 수 있는 암묵적 의존성이었음 | ✅ `app.py`의 `<style>` 블록에 동일한 keyframes를 자체 정의하여 로드 순서와 무관하게 동작하도록 수정 |

---

## ✅ 5차 수정 완료 파일 목록

| 파일 | 수정 내용 |
|------|-----------|
| `database/db_connection.py` | `DB_PORT` 환경변수 반영 |
| `database/query.py` | `get_connection()`을 컨텍스트 매니저로 재구현, 커넥션 누수 방지 |
| `pages/brand_annual.py` | `tickvals` 정렬 통일 |
| `sql/sample_query.py` | "TOP 5" → "TOP 10" 문구 수정 |
| `crawl_data/crawlers.py` | 3개 크롤링 함수에 `try/finally` 적용, `driver.quit()` 보장 |
| `database/insert_faq_data.py` | 죽은 코드(`or None`) 제거 |
| `app.py` | `auroraFloat1`/`auroraFloat2` keyframes 자체 정의 추가 |

---

## 🔴 6차 검토 수정 사항

### 35. `crawl_faq/hyundai_faq.py`, `kia_faq.py`, `tesla_faq.py` — `driver.quit()`가 `try/finally`로 보호되지 않음

| 파일 | 문제 | 수정 |
|------|------|------|
| `crawl_faq/hyundai_faq.py` | 초기 `driver.get(hyun_url)` 및 `driver.quit()` 호출이 try 블록 밖에 있어, 첫 페이지 로딩 등에서 예외 발생 시 `driver.quit()`을 타지 못하고 크롬 프로세스가 남을 수 있음 | ✅ 크롤링 로직 전체를 `try/finally`로 감싸 `driver.quit()`이 항상 호출되도록 수정 |
| `crawl_faq/kia_faq.py` | 동일한 패턴의 문제 | ✅ 동일하게 `try/finally` 적용 |
| `crawl_faq/tesla_faq.py` | 동일한 패턴의 문제 | ✅ 동일하게 `try/finally` 적용 |

> `crawl_data/crawlers.py`는 5차 검토(#32)에서 이미 동일한 문제가 수정되었으나, 같은 패턴을 쓰는 `crawl_faq/*.py` 3개 파일에는 그 수정이 누락되어 있었습니다. 이번 6차 검토에서 3개 파일 모두 동일한 방식(`try/finally`)으로 통일했습니다.

---

## ✅ 6차 수정 완료 파일 목록

| 파일 | 수정 내용 |
|------|-----------|
| `crawl_faq/hyundai_faq.py` | 크롤링 로직을 `try/finally`로 감싸 `driver.quit()` 보장 |
| `crawl_faq/kia_faq.py` | 크롤링 로직을 `try/finally`로 감싸 `driver.quit()` 보장 |
| `crawl_faq/tesla_faq.py` | 크롤링 로직을 `try/finally`로 감싸 `driver.quit()` 보장 |

---

## 🔴 7차 검토 수정 사항 (최종 검토)

> 1~6차 수정 사항 35건을 실제 코드와 전부 대조 검증(정상 반영 확인) 후,
> 실데이터(`nice_age_clean.csv` 등)까지 직접 분석해 새로 발견한 문제입니다.

### 36. `pages/age_brand.py` / `pages/gender_brand.py` — 브랜드 랭킹도 TOP 10 dedup 미달 가능 (24번과 동일 패턴)

| 파일 | 문제 | 수정 |
|------|------|------|
| `pages/age_brand.py` | `get_top_brands_by_age_group(age_group, limit=10)`로만 가져온 뒤 `groupby(...).max()`로 dedup → 24번에서 모델 랭킹에 적용한 것과 동일한 문제가 브랜드 랭킹에도 존재. 실제로 `nice_age_clean.csv`를 확인한 결과 `70대 이상` 등 대부분의 연령대에서 1~10위 안에 동일 브랜드가 중복 기록되어 있어(예: 현대 1위·3위, 기아 2위·4위), dedup 후 **10개 미만(예: 7개)**만 표시되고 있었음 | ✅ `age_model.py`와 동일하게 `limit=30`으로 넉넉히 가져온 뒤 dedup → `head(10)`으로 상위 10개만 표시하도록 수정 |
| `pages/gender_brand.py` | 동일한 구조적 문제. 현재 성별 데이터(`nice_gender_clean.csv`)는 우연히 1~10위 내 중복이 없어 증상은 없었지만 잠재적 위험은 동일 | ✅ 동일하게 `limit=30` + dedup + `head(10)`으로 수정 (예방적 조치) |

### 37. `README.md` — pymysql 통일과 모순되는 기술 스택 배지

| 파일 | 문제 | 수정 |
|------|------|------|
| `README.md` | 26번에서 설치 안내 문단은 pymysql로 고쳤으나, 기술 스택 표의 "DB Connector" 배지는 `mysql-connector-python`으로 남아있었음 | ✅ `PyMySQL` 배지로 교체 |
| `README.md` | 기술 스택에 실제로 쓰이지 않는 `Matplotlib`, `Requests` 배지가 남아있었음(코드/`requirements.txt` 어디에도 없음) | ✅ 제거하고 실제 사용 중인 `undetected-chromedriver` 추가 |

### 38. `README.md` — "MySQL 데이터베이스 생성" 실행 가이드 내용 누락

| 파일 | 문제 | 수정 |
|------|------|------|
| `README.md` | "3. MySQL 데이터베이스 생성" 섹션에 "아래 SQL 파일을 순서대로 실행합니다"라고만 적혀 있고 실제 파일명·명령어가 빠져 있었음 | ✅ `sql/db_setting.sql`, `sql/create_table.sql` 실행 명령과 `.env` 준비 절차를 명시 |

### 39. `README.md` — 프로젝트 구조 오탈자

| 파일 | 문제 | 수정 |
|------|------|------|
| `README.md` | 프로젝트 구조 트리에 `_registration_sql`(확장자 점 누락)로 표기되어 있었음 | ✅ 실제 파일명인 `_registration.sql`로 수정 |

---

## ✅ 7차 수정 완료 파일 목록

| 파일 | 수정 내용 |
|------|-----------|
| `pages/age_brand.py` | `limit=10` → `limit=30`, dedup 후 `head(10)` 적용 |
| `pages/gender_brand.py` | `limit=10` → `limit=30`, dedup 후 `head(10)` 적용 |
| `README.md` | DB Connector 배지 `pymysql`로 수정, 미사용 배지(Matplotlib/Requests) 제거, MySQL 설정 가이드 내용 추가, `_registration.sql` 오탈자 수정 |

> 1~7차에 걸쳐 총 39건의 이슈를 검토·수정했으며, 이번 7차 검토에서 기능적으로 화면에 영향을 주는 이슈는 모두 해소되었습니다.

---

## 🔴 8차 검토 수정 사항 (실제 DB 구축 후 실행 검증)

> 1~7차 수정 사항을 코드 대조만으로 검증한 것을 넘어, 로컬에 MariaDB를 실제로 띄우고
> `db_setting.sql` → `create_table.sql` → `insert_car_data.py` → `insert_faq_data.py` →
> `sql/sample_query.py` → Streamlit 앱(`AppTest`로 8개 페이지 전부 위젯 상호작용까지) 순서로
> **문서에 적힌 절차 그대로 처음부터 끝까지 실행**해서 검증했습니다. 코드 리딩만으로는
> 드러나지 않던 실행 시점 버그 2건을 새로 발견해 수정했습니다.

### 40. `database/insert_car_data.py` — `normalize_model_name()` 커버리지 부족으로 연령/성별 "선호 모델" 데이터 대량 유실

| 파일 | 문제 | 수정 |
|------|------|------|
| `database/insert_car_data.py` | `nice_age_clean.csv`/`nice_gender_clean.csv`(연령·성별 원본)의 모델명은 "더 뉴", "디 올뉴" 세대 접두어와 `(DL3)` 같은 세대 코드, "하이브리드" 접미어가 붙어 있는데, `normalize_model_name()`은 로마숫자·테슬라·봉고 3건만 처리해서 `danawa_model_clean.csv`(Car_Model) 표기와 매칭되지 않는 모델이 대부분 `skipped_no_model`로 누락됨 | ✅ 두 CSV를 실제 대조해 확인된 20개 매핑을 `MODEL_NAME_ALIASES` 사전으로 추가. 접두어를 기계적으로 잘라내는 방식은 danawa 쪽에 "더 뉴 스타리아", "디 올 뉴 팰리세이드"처럼 접두어가 모델명의 일부로 남아있는 케이스(신·구세대를 별도 모델로 관리)와 충돌해 위험하므로, 실데이터 대조로 확인된 케이스만 명시적으로 매핑 |

**실행으로 확인한 효과** (DB 재구축 후 `insert_car_data.py` 실행 로그 비교):

| 테이블 | 수정 전 `skipped_no_model` | 수정 후 | 비고 |
|---|---|---|---|
| `Age_Registration` | 129건 | 30건 | 남은 30건은 danawa 판매 데이터에 아예 없는 다른 브랜드(28건) + `아이오닉 9`(2건, 아직 danawa에 미등재)로 전부 설명됨 |
| `Gender_Registration` | 43건 | 11건 | 남은 11건 전부 다른 브랜드(기아·현대·테슬라 외) |

`pages/age_model.py`에서 "20대" 선택 시 실제 렌더링된 TOP 10 (Streamlit `AppTest`로 실제 위젯 조작해 확인):
- **수정 전**: Model Y, Model 3, 쏘나타 디 엣지, EV3, EV5, EV4, 봉고 3, 포터2, 베뉴, 캐스퍼 일렉트릭 — 실제로는 훨씬 인기 있는 아반떼·투싼·쏘렌토·스포티지·셀토스·코나 등이 전부 누락된 상태였음
- **수정 후**: 쏘렌토, Model Y, 아반떼, 스포티지, Model 3, 쏘나타 디 엣지, 셀토스, EV3, 코나, 투싼 — 정상적으로 인기 모델이 순위에 반영됨

영향받은 화면: `pages/age_model.py`, `pages/gender_model.py` (연령/성별별 선호 모델 순위)

### 41. `sql/sample_query.py` — `fetch_age_ranking()`의 `pd.read_sql()` + `DictCursor` 조합 오작동

| 파일 | 문제 | 수정 |
|------|------|------|
| `sql/sample_query.py` | `get_connection()`은 `cursorclass=DictCursor`로 연결을 맺는데, `fetch_age_ranking()`에서 `pd.read_sql(sql, con=conn)`을 그대로 호출하면 pandas가 `fetchall()`이 반환한 dict 행을 위치 기반 시퀀스로 잘못 해석함(dict를 순회하면 값이 아니라 키가 나오므로). 그 결과 **모든 행의 값이 실제 데이터 대신 컬럼명 문자열 자체("연령대","브랜드명","순위","등록대수")로 채워지는 버그**가 있었음 — 실제로 실행해서 출력을 봐야만 드러나는 문제였고, 코드만 읽어서는 겉보기에 정상적인 pandas 호출이라 1~7차에서는 발견되지 않았음 | ✅ 같은 파일의 다른 3개 함수와 동일하게 `cursor.execute()` + `cursor.fetchall()`로 직접 dict 리스트를 받아 `pd.DataFrame(rows)`로 변환하도록 수정 |

**실행 결과 비교** (`python sql/sample_query.py`):
- 수정 전: 37개 행 전부 `연령대 브랜드명 순위 등록대수` (컬럼명 반복) 출력
- 수정 후: `20대 이하 기아 1 2820`, `20대 이하 현대 2 2302` 등 실제 데이터 정상 출력

---

## ✅ 8차 수정 완료 파일 목록

| 파일 | 수정 내용 |
|------|-----------|
| `database/insert_car_data.py` | `MODEL_NAME_ALIASES` 매핑 사전 추가, `normalize_model_name()`이 이를 우선 조회하도록 수정 |
| `sql/sample_query.py` | `fetch_age_ranking()`을 `pd.read_sql` → `cursor.execute`+`fetchall` 방식으로 교체 |

### 실행 검증 방법 (재현 절차)
```bash
# 1. MariaDB/MySQL 준비 후
mysql -u root < sql/db_setting.sql        # (스크립트 내 your_password를 실제 값으로 치환)
mysql -u root cardb < sql/create_table.sql

# 2. .env 작성 (DB_PASSWORD는 위에서 설정한 값과 동일하게)
cp .env.example .env

# 3. 데이터 적재 — 콘솔에 찍히는 skipped_no_model 값이 0에 가까운지 확인
python database/insert_car_data.py
python database/insert_faq_data.py

# 4. 쿼리 스크립트 실행 검증
python sql/sample_query.py

# 5. 앱 실행 후 연령/성별 → 선호 모델 순위 페이지에서
#    아반떼·투싼·쏘렌토 같은 주력 모델이 정상적으로 표시되는지 확인
streamlit run app.py
```

> 1~8차에 걸쳐 총 41건의 이슈를 검토·수정했습니다. 8차는 문서 검토가 아니라
> 실제 DB 구축 + 데이터 적재 + 쿼리 실행 + Streamlit 페이지 위젯 조작까지
> 전 과정을 재현해 검증했다는 점에서 이전 차수와 차이가 있습니다.

---

## 🔴 9차 검토 수정 사항 (README 안내 명령을 그대로 실행해 재검증)

> 1~8차 수정 사항이 실제 코드에 반영되어 있는지 재확인하고, README에 적힌 명령을
> 한 글자도 바꾸지 않고 그대로(`mysql -u root < sql/db_setting.sql` →
> `mysql -u root < sql/create_table.sql` → `.env` 준비 → `insert_car_data.py` →
> `insert_faq_data.py` → `sql/sample_query.py` → `streamlit run app.py`)
> MariaDB 10.11 환경에 처음부터 새로 실행해 검증하는 과정에서, 8차까지는 발견되지
> 않은 실행 시점 오류를 1건 새로 찾았습니다.

### 42. `sql/create_table.sql` — `USE cardb;` 누락으로 README 안내 명령이 즉시 실패

| 파일 | 문제 | 수정 |
|------|------|------|
| `sql/create_table.sql` | README의 "3. MySQL 데이터베이스 생성" 절차대로 `mysql -u root -p < sql/db_setting.sql` 실행 후 이어서 `mysql -u root -p < sql/create_table.sql`을 실행하면, `create_table.sql` 파일 자체에는 대상 데이터베이스를 선택하는 구문이 없어 `ERROR 1046 (3D000): No database selected`로 즉시 실패함. `db_setting.sql`은 별도 접속 세션에서 `CREATE DATABASE`만 수행하고 끝나므로, 그 세션에서 선택된 데이터베이스가 다음 `mysql` 실행(별도 프로세스)에 이어지지 않음 | ✅ 파일 맨 앞에 `USE cardb;`를 추가하여 `db_setting.sql`에서 생성한 `cardb`를 명시적으로 선택하도록 수정. 이제 README에 적힌 명령을 그대로 실행해도 테이블이 정상 생성됨 |

**실행으로 확인한 효과**: 수정 전에는 `DROP TABLE IF EXISTS FAQ` 등 첫 DDL 문에서 바로 `ERROR 1046 (3D000): No database selected`가 발생해 7개 테이블이 전혀 생성되지 않았고, 이후 `insert_car_data.py` 등 모든 단계가 연쇄적으로 실패했습니다. 수정 후 `mysql -u root < sql/create_table.sql` 단독 실행만으로 `Age_Registration, Brand, Car_Model, FAQ, Gender_Registration, Monthly_Brand_Registration, Monthly_Model_Registration` 7개 테이블이 모두 정상 생성됨을 확인했습니다.

### 검증 완료 사항 (9차, 이상 없음 확인)

- 1~8차 수정 사항 41건: 코드 대조 결과 전부 정상 반영되어 있음을 재확인
- `database/insert_car_data.py` 실행 로그: `skipped_no_model=30`(Age), `11`(Gender)로 8차 문서 수치와 일치
- `python sql/sample_query.py`: 4개 함수 모두 정상 데이터 출력(더 이상 컬럼명이 값으로 나오는 버그 없음)
- `sql/_brand.sql` / `sql/_gender.sql` / `sql/_registration.sql`(총 3591줄, 한글 컬럼 별칭·윈도우 함수 다수 포함): MariaDB에 전체 실행해 구문 오류 없음 확인 (단, `mysql` 클라이언트를 `--default-character-set=utf8mb4` 없이 실행하면 한글 별칭이 깨져 오탐 구문 오류가 날 수 있으므로, 한글 SQL 파일 실행 시에는 클라이언트 문자셋을 utf8mb4로 지정할 것을 권장)
- Streamlit 앱: `streamlit run app.py`로 실제 구동 후 `curl`로 홈/페이지 응답 200 확인, `AppTest`로 9개 페이지 전체의 위젯(셀렉트박스·라디오·멀티셀렉트·텍스트 입력·버튼) 조작까지 실제 DB 데이터로 오류 없이 동작 확인

---

## ✅ 9차 수정 완료 파일 목록

| 파일 | 수정 내용 |
|------|-----------|
| `sql/create_table.sql` | 파일 최상단에 `USE cardb;` 추가 |

> 1~9차에 걸쳐 총 42건의 이슈를 검토·수정했습니다.

---

## 🔴 10차 검토 수정 사항 (Claude 실행 검증 기반 추가 수정)

> 1~9차 수정 사항을 실제로 MariaDB를 구축해 재현 검증하는 과정에서, 문서에 없던 실행 시점 경고 1건을 새로 발견해 수정했습니다.

### 43. `pages/brand_annual.py` — 상세 데이터 테이블 컬럼명 타입 혼용

| 파일 | 문제 | 수정 |
|------|------|------|
| `pages/brand_annual.py` | `df.pivot_table(...).reset_index()` 호출 시 피벗으로 생성된 정수형 컬럼(연도: `2024`, `2025`, ...)에 문자열 컬럼(`"기업명"`)이 다시 합쳐지며 `DataFrame`의 컬럼명이 문자열/정수 혼합 상태가 됨 → `st.dataframe()` 렌더링 시마다 `UserWarning: The DataFrame has column names of mixed type. They will be converted to strings and not roundtrip correctly.` 발생. 당장 화면이 깨지진 않지만 pandas/pyarrow 버전 업그레이드 시 표시 순서가 흐트러지거나 오류로 격상될 잠재적 위험 | ✅ `reset_index()` 직후 `df_pivot.columns = [str(c) for c in df_pivot.columns]`로 전체 컬럼명을 문자열로 통일 |

### 44. 미사용 import / f-string 정리 (정적 분석 기반)

| 파일 | 문제 | 수정 |
|------|------|------|
| `pages/faq.py` | 더 이상 쓰지 않는 `get_faq_columns_debug` import | ✅ import 제거 |
| `crawl_data/run_crawler.py`, `crawl_data/preprocessor.py` | 미사용 `pandas` import | ✅ import 제거 |
| `crawl_data/crawlers.py` | 미사용 `WebDriverWait`, `expected_conditions` import | ✅ import 제거 |
| `crawl_faq/run_faq_crawler.py` (2곳), `crawl_faq/tesla_faq.py` (1곳) | 플레이스홀더가 없는 f-string(`f"..."` 안에 `{}` 없음) | ✅ 일반 문자열로 변경 |

---

## ✅ 10차 수정 완료 파일 목록

| 파일 | 수정 내용 |
|------|-----------|
| `pages/brand_annual.py` | 상세 데이터 테이블 컬럼명을 문자열로 통일해 mixed-type 경고 제거 |
| `pages/faq.py` | 미사용 import 제거 |
| `crawl_data/run_crawler.py` | 미사용 `pandas` import 제거 |
| `crawl_data/preprocessor.py` | 미사용 `pandas` import 제거 |
| `crawl_data/crawlers.py` | 미사용 selenium import 2건 제거 |
| `crawl_faq/run_faq_crawler.py` | placeholder 없는 f-string 2곳 수정 |
| `crawl_faq/tesla_faq.py` | placeholder 없는 f-string 1곳 수정 |

**검증 방법**: 로컬 MariaDB에 `db_setting.sql` → `create_table.sql` → `.env` 구성 → `insert_car_data.py` → `insert_faq_data.py` → `sql/sample_query.py` 순으로 재실행 후, Streamlit 8개 페이지 전체를 `AppTest`로 재구동해 `brand_annual.py`에서 더 이상 mixed-type 경고가 발생하지 않음을 확인, 나머지 7개 페이지도 예외 없이 정상 동작함을 재확인. `pyflakes` 재실행 결과 프로젝트 전체에 경고 0건.

> 1~10차에 걸쳐 총 44건의 이슈를 검토·수정했습니다.

---

## 🔴 11차 검토 수정 사항 (Claude 실행 기반 재검증 및 신규 발견 3건 수정)

> 1~10차 수정 사항을 MariaDB를 직접 구축해 README 절차 그대로 재현 검증한 결과,
> 44건은 모두 코드/실행 결과가 문서와 일치함을 재확인했습니다. 그 과정에서
> 실제로 실행해 로그/경고를 직접 봐야만 드러나는 새로운 문제 3건을 발견해 수정했습니다.

### 45. `sql/sample_query.py` — `fetch_age_ranking()`에 `gubun` 필터 누락으로 브랜드·모델 랭킹 혼재

| 파일 | 문제 | 수정 |
|------|------|------|
| `sql/sample_query.py` | `fetch_age_ranking()`은 "20대 이하 브랜드 선호도"를 조회하는 함수인데 `WHERE` 절에 `gubun = '브랜드'` 조건이 없어, `Age_Registration` 테이블에 함께 저장된 `gubun='모델'`(모델 랭킹) 행까지 그대로 섞여 나옴. 실제 실행해보면 같은 순위(예: 1위)가 두 번 나오고 등록대수도 브랜드 등록대수와 모델 등록대수가 뒤섞여 출력됨(예: 기아 1위 2820대, 기아 1위 508대) | ✅ `AND a.gubun = '브랜드'` 조건 추가. 실행 결과 브랜드별로 순위 1~27위가 중복 없이 정상 출력됨을 확인 |

> `database/query.py`의 실제 앱 쿼리 8개는 모두 `gubun = '브랜드'` / `gubun = '모델'` 필터가 이미 정확히 걸려 있어 Streamlit 화면에는 영향이 없었고, 이 데모 스크립트(`sql/sample_query.py`)에만 있던 문제였습니다.

### 46. `use_container_width` Deprecation 경고 (17곳)

| 파일 | 문제 | 수정 |
|------|------|------|
| `app.py`(3곳), `pages/brand_annual.py`(2곳), `pages/gender_brand.py`(2곳), `pages/brand_top10.py`(1곳), `pages/age_model.py`(2곳), `pages/brand_monthly.py`(2곳), `pages/faq.py`(1곳), `pages/gender_model.py`(2곳), `pages/age_brand.py`(2곳) | `st.button`/`st.plotly_chart`/`st.dataframe`에서 쓰인 `use_container_width=True`가 설치된 Streamlit(1.58)에서 "2025-12-31 이후 제거 예정, `width='stretch'`로 교체하라"는 Deprecation 경고를 발생시킴. 현재는 정상 동작하지만 제거 예정일이 이미 지난 시점이라 향후 버전 업그레이드 시 깨질 위험이 있었음 | ✅ 17곳 전부 `use_container_width=True` → `width="stretch"`로 교체. 교체 후 재실행 결과 Deprecation 경고 완전히 사라짐을 확인 |

### 47. `sidebar_utils.py` — 셀렉트박스 4곳의 빈 label로 인한 접근성 경고

| 파일 | 문제 | 수정 |
|------|------|------|
| `sidebar_utils.py` | 사이드바의 브랜드/성별/연령/FAQ 셀렉트박스 4곳이 `st.selectbox("", ...)` 형태로 label을 빈 문자열로 두고 `label_visibility="collapsed"`로 숨기고 있었음. Streamlit이 "접근성상 빈 label은 권장되지 않으며 향후 예외로 격상될 수 있다"는 경고를 매 렌더링마다 콘솔에 출력함 | ✅ label을 각각 `"브랜드별 메뉴 선택"`, `"성별 메뉴 선택"`, `"연령별 메뉴 선택"`, `"FAQ 메뉴 선택"`으로 채우고 `label_visibility="collapsed"`는 그대로 유지 → 화면에는 기존과 동일하게 보이지 않으면서(시각적 변화 없음) 스크린리더 접근성은 확보되고 경고도 사라짐 |

---

## ✅ 11차 수정 완료 파일 목록

| 파일 | 수정 내용 |
|------|-----------|
| `sql/sample_query.py` | `fetch_age_ranking()`에 `gubun = '브랜드'` 필터 추가, 관련 설명 docstring 보강 |
| `app.py` | `use_container_width=True` 3곳 → `width="stretch"` |
| `pages/brand_annual.py` | `use_container_width=True` 2곳 → `width="stretch"` |
| `pages/gender_brand.py` | `use_container_width=True` 2곳 → `width="stretch"` |
| `pages/brand_top10.py` | `use_container_width=True` 1곳 → `width="stretch"` |
| `pages/age_model.py` | `use_container_width=True` 2곳 → `width="stretch"` |
| `pages/brand_monthly.py` | `use_container_width=True` 2곳 → `width="stretch"` |
| `pages/faq.py` | `use_container_width=True` 1곳 → `width="stretch"` |
| `pages/gender_model.py` | `use_container_width=True` 2곳 → `width="stretch"` |
| `pages/age_brand.py` | `use_container_width=True` 2곳 → `width="stretch"` |
| `sidebar_utils.py` | 셀렉트박스 4곳의 빈 label을 설명형 문자열로 교체(시각적 표시는 동일하게 숨김 유지) |

**검증 방법**: MariaDB를 직접 구축해 `db_setting.sql`→`create_table.sql`→`.env`→`insert_car_data.py`→`insert_faq_data.py`→`sql/sample_query.py`→Streamlit 9개 페이지(`app.py` + 8개) 전체를 `AppTest`로 재구동. `sample_query.py`의 브랜드 랭킹 출력이 중복 없이 27개 행으로 정상화됨을 확인, `use_container_width` Deprecation 경고 및 빈 label 접근성 경고가 콘솔에서 완전히 사라졌음을 확인, 9개 페이지 전부 예외 없이 정상 동작 재확인.

> 1~11차에 걸쳐 총 47건의 이슈를 검토·수정했습니다.

---

## 📋 평가서 보완사항 반영

> 팀 평가서(발표 피드백)에서 지적된 아래 항목을 12차로 추가 반영했습니다.
>
> **지적 내용**: "크롤링 대상 사이트들의 구조가 바뀌면 데이터 수집이 중단될 수 있는 만큼,
> 크롤링 실패 시 로깅이나 수집 성공 여부를 검증하는 로직이 함께 있었다면 운영 안정성 면에서
> 더 견고한 시스템이 되었을 것 같습니다."

### 48. 크롤링 실패·경고를 파일로 기록하는 로깅 체계 부재

| 파일 | 문제 | 수정 |
|------|------|------|
| `crawl_data/crawlers.py` | `except Exception: continue`, `except Exception: pass` 등으로 실패 원인이 콘솔에도 남지 않고 그냥 무시됨 | ✅ `logging` 기반 공통 로거(`log_utils.get_logger`) 도입, 모든 `print`를 `logger.info/warning/error`로 교체. 콘솔과 `logs/crawl.log` 파일에 동시 기록 |
| `crawl_data/run_crawler.py` | 동일 | ✅ 동일 로거 적용 |
| `crawl_faq/hyundai_faq.py`, `kia_faq.py`, `tesla_faq.py` | `print`로만 진행 상황·에러를 출력해 실행 종료 후에는 원인 추적 불가 | ✅ 동일 로거 적용, 에러/경고성 메시지는 `logger.error`/`logger.warning`으로 구분 |
| `crawl_faq/run_faq_crawler.py` | 동일 | ✅ 동일 로거 적용 |
| `.gitignore` | 로그 파일이 제외 목록에 없음 | ✅ `logs/` 추가 |

**신규 파일**: `crawl_data/log_utils.py`, `crawl_faq/log_utils.py` — 콘솔 + `logs/crawl.log` 파일에 동시 출력하는 공통 로거

### 49. 사이트 구조 변경 시 수집 성공 여부를 확인할 방법 부재

| 파일 | 문제 | 수정 |
|------|------|------|
| `crawl_data/crawlers.py` | 셀렉터(`table.recordTable`, `.title`, `.num` 등)가 사이트 구조 변경으로 더 이상 맞지 않아도 조용히 빈 결과만 반환됨. "이번 달은 원래 데이터가 없다"와 "구조가 바뀌어 못 긁었다"를 구분할 수 없었음 | ✅ 각 수집 함수 내부에 행(row) 개수가 0인 시점마다 `logger.warning`으로 "구조 변경 의심" 기록. 다나와 브랜드/모델 함수는 `_validate_coverage()`로 대상 연월 대비 실제 수집된 연월의 커버율을 계산해 70% 미만이면 경고. 나이스블루마크 함수는 성별·연령대·모델/브랜드 조합(기대 16종) 대비 실제 수집된 조합 수를 비교해 커버율 경고 |
| `crawl_faq/hyundai_faq.py`, `kia_faq.py` | 카테고리 탭이나 항목 리스트가 0개로 조회돼도 별다른 표시 없이 다음 단계로 진행됨 | ✅ 카테고리 탭 미검출, 페이지 내 항목 0개 시점마다 `logger.warning`으로 구조 변경 의심 기록 |
| `crawl_faq/tesla_faq.py` | 콘텐츠 영역을 못 찾거나 최종 추출 항목이 0개여도 조용히 다음 페이지로 진행됨 | ✅ 콘텐츠 영역 미검출, 페이지별 추출 항목 0개, 전체 결과 0건 시점마다 각각 `logger.warning`/`logger.error` 기록 |
| `crawl_data/run_crawler.py` | 각 단계 성공 여부를 `if not df.empty:` 로만 확인하고, 일부만 비어도 "완료" 메시지만 출력 | ✅ 3개 수집 단계(브랜드/모델/나이스블루마크)의 건수·성패를 모아 실행 마지막에 요약 리포트 출력. 하나라도 실패 시 `sys.exit(1)`로 0이 아닌 종료 코드 반환 |
| `crawl_faq/run_faq_crawler.py` | 동일 | ✅ 3개 브랜드(현대/기아/테슬라) 수집 결과 요약 리포트 추가, 실패 시 `sys.exit(1)` |

**검증 방법(로직 확인)**: `python -m py_compile`로 6개 수정 파일 전체 문법 오류 없음을 확인. 실제 사이트 접속 없이도 `_validate_coverage()`, `get_logger()` 로직 자체는 단위 실행으로 정상 동작 확인. 실제 사이트 구조 변경 재현은 네트워크 환경상 어려워, 코드 리뷰 및 로직 검토로 대체.

> 12차에서 평가서 보완사항 2건(로깅 부재, 검증 로직 부재)을 추가 반영해 총 49건이 되었습니다.




