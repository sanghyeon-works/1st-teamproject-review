import os
import sys
import pandas as pd
from hyundai_faq import get_hyundai_faq
from kia_faq import get_kia_faq
from tesla_faq import get_tesla_faq
from faq_preprocessor import clean_hyundai, clean_kia, clean_tesla
from log_utils import get_logger

logger = get_logger("crawl_faq.run_faq_crawler")


# ==========================================
# 브랜드별 FAQ CSV 컬럼 구조
# ==========================================
# 현대/기아: 브랜드, 카테고리, 질문, 답변  (대분류 없음)
# 테슬라:    브랜드, 대분류, 카테고리, 질문, 답변
#
# all_faq_clean.csv 통합 컬럼: 브랜드, 대분류, 카테고리, 질문, 답변
# → 현대/기아에 빈 '대분류' 컬럼을 추가하여 구조를 통일합니다.
# ==========================================

def ensure_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    모든 브랜드 df의 컬럼 순서를 통일합니다.
    '대분류'가 없으면 빈 문자열로 추가합니다.
    """
    if "대분류" not in df.columns:
        df = df.copy()
        df.insert(1, "대분류", "")
    # 최종 컬럼 순서 보장
    return df[["브랜드", "대분류", "카테고리", "질문", "답변"]]


def main():
    base_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "faq_data")
    raw_dir = os.path.join(base_dir, "raw")
    processed_dir = os.path.join(base_dir, "processed")
    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(processed_dir, exist_ok=True)

    # [수집 성공 여부 검증] 단계별 결과를 담아 마지막에 요약 리포트로 출력합니다.
    results: dict[str, tuple[int, bool]] = {}

    # ── 1. 현대 ──────────────────────────────────────────────────
    logger.info("===================================")
    logger.info(" 🚗 1. 현대자동차 FAQ 수집")
    logger.info("===================================")
    df_hyundai_raw = get_hyundai_faq()

    if not df_hyundai_raw.empty:
        df_hyundai_raw.to_csv(
            os.path.join(raw_dir, "hyundai_faq_raw.csv"),
            index=False, encoding="utf-8-sig"
        )
        logger.info(f"  ✅ Raw 저장 완료: {len(df_hyundai_raw)}개")

        df_hyundai_clean = ensure_columns(clean_hyundai(df_hyundai_raw))
        df_hyundai_clean.to_csv(
            os.path.join(processed_dir, "hyundai_faq_clean.csv"),
            index=False, encoding="utf-8-sig"
        )
        logger.info(f"  ✅ Processed 저장 완료: {len(df_hyundai_clean)}개\n")
        results["현대 FAQ"] = (len(df_hyundai_raw), False)
    else:
        logger.error("  ❌ 현대 FAQ 데이터 수집 결과 0건 - crawl.log에서 원인 확인 필요\n")
        df_hyundai_clean = pd.DataFrame()
        results["현대 FAQ"] = (0, True)

    # ── 2. 기아 ──────────────────────────────────────────────────
    logger.info("===================================")
    logger.info(" 🚗 2. 기아자동차 FAQ 수집")
    logger.info("===================================")
    df_kia_raw = get_kia_faq()

    if not df_kia_raw.empty:
        df_kia_raw.to_csv(
            os.path.join(raw_dir, "kia_faq_raw.csv"),
            index=False, encoding="utf-8-sig"
        )
        logger.info(f"  ✅ Raw 저장 완료: {len(df_kia_raw)}개")

        df_kia_clean = ensure_columns(clean_kia(df_kia_raw))
        df_kia_clean.to_csv(
            os.path.join(processed_dir, "kia_faq_clean.csv"),
            index=False, encoding="utf-8-sig"
        )
        logger.info(f"  ✅ Processed 저장 완료: {len(df_kia_clean)}개\n")
        results["기아 FAQ"] = (len(df_kia_raw), False)
    else:
        logger.error("  ❌ 기아 FAQ 데이터 수집 결과 0건 - crawl.log에서 원인 확인 필요\n")
        df_kia_clean = pd.DataFrame()
        results["기아 FAQ"] = (0, True)

    # ── 3. 테슬라 ────────────────────────────────────────────────
    logger.info("===================================")
    logger.info(" ⚡ 3. 테슬라 FAQ 수집")
    logger.info("===================================")
    df_tesla_raw = get_tesla_faq()

    if not df_tesla_raw.empty:
        df_tesla_raw.to_csv(
            os.path.join(raw_dir, "tesla_faq_raw.csv"),
            index=False, encoding="utf-8-sig"
        )
        logger.info(f"  ✅ Raw 저장 완료: {len(df_tesla_raw)}개")

        df_tesla_clean = ensure_columns(clean_tesla(df_tesla_raw))
        df_tesla_clean.to_csv(
            os.path.join(processed_dir, "tesla_faq_clean.csv"),
            index=False, encoding="utf-8-sig"
        )
        logger.info(f"  ✅ Processed 저장 완료: {len(df_tesla_clean)}개\n")
        results["테슬라 FAQ"] = (len(df_tesla_raw), False)
    else:
        logger.error("  ❌ 테슬라 FAQ 데이터 수집 결과 0건 - crawl.log에서 원인 확인 필요\n")
        df_tesla_clean = pd.DataFrame()
        results["테슬라 FAQ"] = (0, True)

    # ── 4. 전체 통합 저장 ────────────────────────────────────────
    logger.info("===================================")
    logger.info(" 📦 4. 전체 통합 CSV 저장")
    logger.info("===================================")

    dfs = [
        df for df in [df_hyundai_clean, df_kia_clean, df_tesla_clean]
        if not df.empty
    ]

    if dfs:
        df_all = pd.concat(dfs, ignore_index=True)
        df_all.to_csv(
            os.path.join(processed_dir, "all_faq_clean.csv"),
            index=False, encoding="utf-8-sig"
        )
        logger.info("  ✅ 전체 통합 저장 완료!")
        logger.info(f"     - 현대: {len(df_hyundai_clean) if not df_hyundai_clean.empty else 0}개")
        logger.info(f"     - 기아: {len(df_kia_clean) if not df_kia_clean.empty else 0}개")
        logger.info(f"     - 테슬라: {len(df_tesla_clean) if not df_tesla_clean.empty else 0}개")
        logger.info(f"     - 합계: {len(df_all)}개")

    # [수집 성공 여부 검증] 최종 요약 리포트
    logger.info("===================================")
    logger.info(" 📊 FAQ 크롤링 실행 결과 요약")
    logger.info("===================================")
    has_failure = False
    for name, (count, failed) in results.items():
        status = "⚠️ 확인 필요" if failed else "정상"
        logger.info(f"  - {name}: {count}건 수집 ({status})")
        has_failure = has_failure or failed

    logger.info("📁 저장 위치:")
    logger.info(f"   Raw      : {raw_dir}")
    logger.info(f"   Processed: {processed_dir}")

    if has_failure:
        logger.error("일부 브랜드에서 FAQ 수집 실패가 발견되었습니다. logs/crawl.log 를 확인해주세요.")
        sys.exit(1)  # 스케줄러/CI 등 자동화 환경에서 실패를 감지할 수 있도록 0이 아닌 코드로 종료
    else:
        logger.info("🎉 FAQ 전체 파이프라인이 정상적으로 완료되었습니다!")


if __name__ == "__main__":
    main()
