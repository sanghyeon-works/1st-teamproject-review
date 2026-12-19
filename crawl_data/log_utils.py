"""
크롤링 공통 로깅 유틸리티.

- 콘솔 + 파일(logs/crawl.log) 동시 출력
- 크롤링 실패(셀렉터 미검출, 예외 등)를 나중에 추적할 수 있도록 기록하기 위한 목적
"""
import logging
import os


def get_logger(name: str) -> logging.Logger:
    log_dir = os.path.join(os.path.dirname(__file__), "..", "logs")
    os.makedirs(log_dir, exist_ok=True)

    logger = logging.getLogger(name)
    if logger.handlers:  # 이미 설정된 경우 중복 핸들러 방지
        return logger

    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")

    file_handler = logging.FileHandler(
        os.path.join(log_dir, "crawl.log"), encoding="utf-8"
    )
    file_handler.setFormatter(fmt)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(fmt)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    return logger
