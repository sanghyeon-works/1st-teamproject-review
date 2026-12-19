from datetime import date

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time

from log_utils import get_logger

logger = get_logger("crawl_data.crawlers")


def setup_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--start-maximized")
    return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)


def _build_target_months(start_year: int, end_year: int) -> list[str]:
    """
    start_year ~ end_year 범위의 연월 목록을 생성합니다.
    현재 날짜 기준으로 아직 지나지 않은 미래 월은 포함하지 않습니다.
    """
    today = date.today()
    months = []
    for year in range(start_year, end_year + 1):
        for month in range(1, 13):
            if year > today.year:
                break
            if year == today.year and month > today.month:
                break
            months.append(f"{year}-{month:02d}-00")
    return months


def _validate_coverage(df: pd.DataFrame, name: str, target_months: list[str],
                        month_col: str = "연월", min_ratio: float = 0.7) -> None:
    """
    [수집 성공 여부 검증]
    대상 월(target_months) 대비 실제로 수집된 월이 얼마나 되는지 확인합니다.
    - 특정 월이 통째로 비었다면: 그 달에 실제로 데이터가 없는 경우일 수도 있지만,
      사이트 구조(셀렉터)가 바뀌어 못 긁었을 가능성도 있으므로 경고 로그를 남깁니다.
    - 커버율이 min_ratio 미만이면 구조 변경 가능성이 높다고 판단해 error 로그를 남깁니다.
    """
    if df.empty:
        logger.error(f"[{name}] 수집 결과가 완전히 비어 있습니다. "
                      f"사이트 구조 변경 또는 접속 실패 가능성이 매우 높습니다.")
        return

    collected_months = set(df[month_col].unique()) if month_col in df.columns else set()
    missing_months = [m for m in target_months if m not in collected_months]
    ratio = 1 - (len(missing_months) / len(target_months)) if target_months else 1.0

    if ratio < min_ratio:
        logger.warning(
            f"[{name}] 수집 커버율 {ratio:.0%} (기대 최소 {min_ratio:.0%} 미달). "
            f"누락된 연월: {missing_months} → 사이트 구조 변경 여부 확인 필요"
        )
    elif missing_months:
        logger.info(
            f"[{name}] 수집 커버율 {ratio:.0%}, 일부 누락({missing_months})이 있으나 "
            f"허용 범위 내입니다."
        )
    else:
        logger.info(f"[{name}] 수집 커버율 100% - 정상")


def get_danawa_brand_sales(start_year: int, end_year: int) -> pd.DataFrame:
    """1. 다나와 자동차: 브랜드별 총 판매량"""
    driver = setup_driver()
    all_data = []
    target_months = _build_target_months(start_year, end_year)

    try:
        for month in target_months:
            url = f"https://auto.danawa.com/auto/?Work=record&Tab=Grand&Month={month}&MonthTo="
            driver.get(url)
            time.sleep(2)
            logger.info(f"다나와 브랜드 전체 [{month}] 수집 중...")

            try:
                rows = driver.find_elements(By.CSS_SELECTOR, "table.recordTable tbody tr")
                if not rows:
                    logger.warning(
                        f"[다나와 브랜드] {month} - 테이블 행을 찾지 못했습니다 "
                        f"(table.recordTable tbody tr). 사이트 구조 변경 의심."
                    )
                for row in rows:
                    try:
                        brand = row.find_element(By.CSS_SELECTOR, ".title").text
                        sales = row.find_element(By.CSS_SELECTOR, ".num").text
                        all_data.append({"연월": month, "브랜드": brand, "판매량": sales})
                    except Exception as e:
                        logger.error(f"[다나와 브랜드] {month} 행 파싱 실패: {e}")
                        continue
            except Exception as e:
                logger.error(f"[다나와 브랜드] {month} 페이지 조회 자체가 실패했습니다: {e}")
    finally:
        driver.quit()

    df = pd.DataFrame(all_data)
    _validate_coverage(df, "다나와 브랜드 판매량", target_months)
    return df


def get_danawa_model_top10(start_year: int, end_year: int) -> pd.DataFrame:
    """2. 다나와 자동차: 모델별 TOP 10"""
    driver = setup_driver()
    all_data = []
    target_months = _build_target_months(start_year, end_year)
    brand_codes = {"현대": "303", "기아": "307", "테슬라": "611"}

    try:
        for month in target_months:
            for brand_name, brand_code in brand_codes.items():
                url = f"https://auto.danawa.com/auto/?Work=record&Tab=Model&Brand={brand_code}&Month={month}&MonthTo="
                driver.get(url)
                time.sleep(2)
                logger.info(f"다나와 모델별 [{month} - {brand_name}] 수집 중...")

                try:
                    rows = driver.find_elements(
                        By.CSS_SELECTOR,
                        "table.recordTable.model tbody tr:not(.sub_model)"
                    )
                    if not rows:
                        logger.warning(
                            f"[다나와 모델] {month} - {brand_name} - 테이블 행을 찾지 못했습니다 "
                            f"(table.recordTable.model). 사이트 구조 변경 의심."
                        )
                    valid_rank = 1

                    for row in rows:
                        if valid_rank > 10:
                            break
                        try:
                            model_name = row.find_element(By.CSS_SELECTOR, ".title").text.strip()
                            sales = row.find_element(By.CSS_SELECTOR, ".num").text.strip()

                            if not model_name or not sales:
                                continue

                            all_data.append({
                                "연월": month, "브랜드": brand_name,
                                "순위": valid_rank, "모델": model_name, "판매량": sales,
                            })
                            valid_rank += 1
                        except Exception as e:
                            logger.error(
                                f"[다나와 모델] {month} - {brand_name} 행 파싱 실패: {e}"
                            )
                            continue
                except Exception as e:
                    logger.error(
                        f"[다나와 모델] {month} - {brand_name} 페이지 조회 자체가 실패했습니다: {e}"
                    )
    finally:
        driver.quit()

    df = pd.DataFrame(all_data)
    _validate_coverage(df, "다나와 모델 TOP10", target_months)
    return df


def get_nice_demographics() -> pd.DataFrame:
    logger.info("▶ [나이스블루마크] 연령/성별 TOP 30 수집 시작...")
    driver = setup_driver()
    all_data = []
    base_url = "https://www.nicebluemark.co.kr/stat/statisticsCenter"

    # [검증 기준] 성별 2종 + 연령대 6종 = 8개 조합 × (모델/브랜드 2종) = 16개 조합이
    # 정상적으로 데이터를 반환해야 함. 이 개수를 기대치로 삼아 커버율을 계산합니다.
    gender_values = {"M": "남성", "F": "여성"}
    age_values = {
        "20": "20대 이하", "30": "30대", "40": "40대",
        "50": "50대", "60": "60대", "70": "70대 이상",
    }
    expected_combo_count = (len(gender_values) + len(age_values)) * 2  # 모델/브랜드

    try:
        def extract_tabs(target_type):
            data = []
            table_id = "#modelTable" if target_type == "모델" else "#brandTable"

            def safe_click(selector):
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                for elem in elements:
                    if elem.is_displayed():
                        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", elem)
                        time.sleep(0.5)
                        driver.execute_script("arguments[0].click();", elem)
                        time.sleep(2)
                        return True
                logger.warning(f"  [!] {selector} 버튼을 화면에서 찾을 수 없습니다. "
                                f"사이트 구조 변경 의심.")
                return False

            # --- 1. 성별 탭 순회 ---
            try:
                safe_click("li.tab-bar__item[data-name='gender']")
            except Exception as e:
                logger.error(f"  [!] 성별 메인 탭 클릭 에러: {e}")

            for val, label in gender_values.items():
                clicked = safe_click(f"li.c-chip__item[data-value='{val}']")

                rows = driver.find_elements(By.CSS_SELECTOR, f"{table_id} tbody tr")
                logger.info(f"  -> [{target_type} - 성별({label})] 표에서 찾은 줄 개수: {len(rows)}")
                if clicked and not rows:
                    logger.warning(
                        f"  [!] [{target_type} - 성별({label})] 탭 클릭은 성공했지만 "
                        f"행이 0개입니다. 테이블 셀렉터({table_id}) 변경 의심."
                    )

                valid_count = 0
                for row in rows:
                    if valid_count >= 30:
                        break
                    try:
                        sales = row.find_element(By.CSS_SELECTOR, ".cell--sales").text.strip()
                        rank = str(valid_count + 1)

                        if target_type == "모델":
                            brand = row.find_element(By.CSS_SELECTOR, ".brand").text.strip()
                            model = row.find_element(By.CSS_SELECTOR, ".name").text.strip()
                            data.append({
                                "분류": "성별", "구분": label, "타입": target_type,
                                "순위": rank, "브랜드명": brand, "모델명": model, "등록량": sales,
                            })
                        else:
                            brand = row.find_element(By.CSS_SELECTOR, ".name").text.strip()
                            data.append({
                                "분류": "성별", "구분": label, "타입": target_type,
                                "순위": rank, "브랜드명": brand, "모델명": "-", "등록량": sales,
                            })
                        valid_count += 1
                    except Exception as e:
                        logger.error(
                            f"  [!] [{target_type} - 성별({label})] 행 파싱 실패: {e}"
                        )
                        continue

            # --- 2. 연령대 탭 순회 ---
            try:
                safe_click("li.tab-bar__item[data-name='age']")
            except Exception as e:
                logger.error(f"  [!] 연령대 메인 탭 클릭 에러: {e}")

            for val, label in age_values.items():
                clicked = safe_click(f"li.c-chip__item[data-value='{val}']")

                rows = driver.find_elements(By.CSS_SELECTOR, f"{table_id} tbody tr")
                logger.info(f"  -> [{target_type} - 연령대({label})] 표에서 찾은 줄 개수: {len(rows)}")
                if clicked and not rows:
                    logger.warning(
                        f"  [!] [{target_type} - 연령대({label})] 탭 클릭은 성공했지만 "
                        f"행이 0개입니다. 테이블 셀렉터({table_id}) 변경 의심."
                    )

                valid_count = 0
                for row in rows:
                    if valid_count >= 30:
                        break
                    try:
                        sales = row.find_element(By.CSS_SELECTOR, ".cell--sales").text.strip()
                        rank = str(valid_count + 1)

                        if target_type == "모델":
                            brand = row.find_element(By.CSS_SELECTOR, ".brand").text.strip()
                            model = row.find_element(By.CSS_SELECTOR, ".name").text.strip()
                            data.append({
                                "분류": "연령대", "구분": label, "타입": target_type,
                                "순위": rank, "브랜드명": brand, "모델명": model, "등록량": sales,
                            })
                        else:
                            brand = row.find_element(By.CSS_SELECTOR, ".name").text.strip()
                            data.append({
                                "분류": "연령대", "구분": label, "타입": target_type,
                                "순위": rank, "브랜드명": brand, "모델명": "-", "등록량": sales,
                            })
                        valid_count += 1
                    except Exception as e:
                        logger.error(
                            f"  [!] [{target_type} - 연령대({label})] 행 파싱 실패: {e}"
                        )
                        continue

            return data

        # 1. 신차 모델 순위 수집
        logger.info("  [1] 신차 모델 TOP 30 수집 진입 중...")
        try:
            driver.get(base_url)
            time.sleep(3)
            more_model_btn = driver.find_element(By.XPATH, "//*[contains(text(), '더 많은 모델')]")
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", more_model_btn)
            time.sleep(1)
            driver.execute_script("arguments[0].click();", more_model_btn)
            logger.info("    -> '더 많은 모델 보기' 클릭 완료!")
            time.sleep(3)
            all_data.extend(extract_tabs("모델"))
        except Exception as e:
            logger.error(f"  [!] 모델 상세 페이지 진입 실패: {e}")

        # 2. 신차 브랜드 순위 수집
        logger.info("  [2] 신차 브랜드 TOP 30 수집 진입 중...")
        try:
            driver.get(base_url)
            time.sleep(3)
            more_brand_btn = driver.find_element(By.XPATH, "//*[contains(text(), '더 많은 브랜드')]")
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", more_brand_btn)
            time.sleep(1)
            driver.execute_script("arguments[0].click();", more_brand_btn)
            logger.info("    -> '더 많은 브랜드 보기' 클릭 완료!")
            time.sleep(3)
            all_data.extend(extract_tabs("브랜드"))
        except Exception as e:
            logger.error(f"  [!] 브랜드 상세 페이지 진입 실패: {e}")

    finally:
        driver.quit()

    df = pd.DataFrame(all_data)

    # [검증] 실제 수집된 (분류,구분,타입) 조합 수를 기대 조합 수와 비교
    if df.empty:
        logger.error("[나이스블루마크] 수집 결과가 완전히 비어 있습니다. "
                      "사이트 구조 변경 또는 접속 실패 가능성이 매우 높습니다.")
    else:
        actual_combo_count = df[["분류", "구분", "타입"]].drop_duplicates().shape[0]
        ratio = actual_combo_count / expected_combo_count
        if ratio < 0.7:
            logger.warning(
                f"[나이스블루마크] 수집된 조합 {actual_combo_count}/{expected_combo_count}개 "
                f"(커버율 {ratio:.0%}) - 기대치 미달. 사이트 구조 변경 여부 확인 필요"
            )
        else:
            logger.info(
                f"[나이스블루마크] 수집된 조합 {actual_combo_count}/{expected_combo_count}개 "
                f"(커버율 {ratio:.0%}) - 정상"
            )

    return df
