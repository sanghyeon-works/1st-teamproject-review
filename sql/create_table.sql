-- ==========================================
-- DB 초기화 및 테이블 재생성 스크립트
-- ==========================================
-- 실행 전 주의: 기존 데이터가 모두 삭제됩니다!
-- 실행 순서: 이 파일 전체를 MySQL에서 실행하세요

-- 0. 대상 데이터베이스 선택 (db_setting.sql에서 생성한 cardb 사용)
USE cardb;

-- 1. 외래키 체크 비활성화 (안전한 DROP을 위해)
SET FOREIGN_KEY_CHECKS = 0;

-- 2. 기존 테이블 삭제 (존재하면 삭제)
DROP TABLE IF EXISTS FAQ;
DROP TABLE IF EXISTS Gender_Registration;
DROP TABLE IF EXISTS Age_Registration;
DROP TABLE IF EXISTS Monthly_Brand_Registration;
DROP TABLE IF EXISTS Monthly_Model_Registration;
DROP TABLE IF EXISTS Car_Model;
DROP TABLE IF EXISTS Brand;

-- 3. 외래키 체크 재활성화
SET FOREIGN_KEY_CHECKS = 1;

-- ==========================================
-- 테이블 생성
-- ==========================================

-- 1. 브랜드 테이블 (Brand)
CREATE TABLE Brand (
    brand_id    INT          NOT NULL,
    brand_name  VARCHAR(50)  NOT NULL,
    PRIMARY KEY (brand_id)
);

-- 2. 모델 테이블 (Car_Model)
CREATE TABLE Car_Model (
    model_id    INT           NOT NULL,
    brand_id    INT           NOT NULL,
    model_name  VARCHAR(100)  NOT NULL,
    PRIMARY KEY (model_id),
    FOREIGN KEY (brand_id) REFERENCES Brand(brand_id)
);

-- 3. 월별/모델별 등록 데이터 테이블 (Monthly_Model_Registration)
CREATE TABLE Monthly_Model_Registration (
    reg_id              INT  NOT NULL,
    model_id            INT  NOT NULL,
    brand_name          VARCHAR(50)  NOT NULL,
    year                INT  NOT NULL,
    month               INT  NOT NULL,
    monthly_reg_count   INT  NOT NULL,
    PRIMARY KEY (reg_id),
    FOREIGN KEY (model_id) REFERENCES Car_Model(model_id)
);

-- 4. 월별/브랜드별 등록 데이터 테이블 (Monthly_Brand_Registration)
CREATE TABLE Monthly_Brand_Registration (
    sales_id    INT  NOT NULL AUTO_INCREMENT,
    brand_id    INT  NOT NULL,
    year        INT  NOT NULL,
    month       INT  NOT NULL,
    sales_count INT  NOT NULL,
    PRIMARY KEY (sales_id),
    FOREIGN KEY (brand_id) REFERENCES Brand(brand_id)
);

-- 5. 연령대별 통계 테이블 (Age_Registration)
CREATE TABLE Age_Registration (
    age_reg_id      INT          NOT NULL AUTO_INCREMENT,
    brand_id        INT          NULL,
    model_id        INT          NULL,
    age_group       VARCHAR(20)  NOT NULL,
    gubun           VARCHAR(20)  NOT NULL,
    ranking         INT          NOT NULL,
    age_reg_count   INT          NOT NULL,
    PRIMARY KEY (age_reg_id),
    FOREIGN KEY (brand_id) REFERENCES Brand(brand_id),
    FOREIGN KEY (model_id) REFERENCES Car_Model(model_id)
);

-- 6. 성별 통계 테이블 (Gender_Registration)
CREATE TABLE Gender_Registration (
    gender_reg_id   INT          NOT NULL,
    brand_id        INT          NULL,
    model_id        INT          NULL,
    gender          VARCHAR(20)  NOT NULL,
    gubun           VARCHAR(20)  NOT NULL,
    ranking         INT          NOT NULL,
    gender_reg_count INT         NOT NULL,
    PRIMARY KEY (gender_reg_id),
    FOREIGN KEY (brand_id) REFERENCES Brand(brand_id),
    FOREIGN KEY (model_id) REFERENCES Car_Model(model_id)
);

-- 7. FAQ 테이블
CREATE TABLE FAQ (
    faq_id      INT   NOT NULL AUTO_INCREMENT,
    brand_id    INT   NULL,
    category    VARCHAR(50)  NOT NULL,
    question    TEXT  NOT NULL,
    answer      TEXT  NOT NULL,
    PRIMARY KEY (faq_id),
    FOREIGN KEY (brand_id) REFERENCES Brand(brand_id)
);
