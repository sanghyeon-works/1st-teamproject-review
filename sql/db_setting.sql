-- ==========================================
-- DB 및 계정 초기 설정 스크립트
-- ==========================================
-- 실행 환경: MySQL root 계정으로 실행
-- 실행 순서: 이 파일 → create_table.sql → 데이터 삽입
-- ==========================================

-- 1. 데이터베이스 생성
CREATE DATABASE IF NOT EXISTS cardb
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

-- 2. 계정 생성 (없을 때만)
--    실행 전 아래 'testpass123' 부분을 실제 비밀번호로 바꾸세요.
CREATE USER IF NOT EXISTS 'skn_ai'@'%' IDENTIFIED BY 'testpass123';
CREATE USER IF NOT EXISTS 'skn_ai'@'localhost' IDENTIFIED BY 'testpass123';

-- 3. 권한 부여
GRANT ALL PRIVILEGES ON cardb.* TO 'skn_ai'@'%';
GRANT ALL PRIVILEGES ON cardb.* TO 'skn_ai'@'localhost';
FLUSH PRIVILEGES;

-- 4. 권한 확인
SHOW GRANTS FOR 'skn_ai'@'%';

-- ==========================================
-- 실행 후 .env 파일 작성 방법
-- ==========================================
-- cp .env.example .env
-- .env 파일을 열어 DB_PASSWORD=testpass123 로 수정
-- ==========================================
