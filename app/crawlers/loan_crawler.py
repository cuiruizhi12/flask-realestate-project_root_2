# ============================================================
# File: app/services/loan_crawler.py
# ============================================================

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

import logging

# ------------------------------------------------------------
# Flask / DB import
# ------------------------------------------------------------
from app import create_app
from app.db import db
from app.models.loan_crawling import LoanCrawling   # 🔥 모델 경로 명확히

# ------------------------------------------------------------
# Logging 설정
# ------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

# ------------------------------------------------------------
# Flask app 생성
# ------------------------------------------------------------
app = create_app()


def run_loan_crawling():
    with app.app_context():

        # 🔥 테이블 생성 보장
        db.create_all()

        logging.info("Housing Loan Crawling started")

        driver = None
        all_data = []

        try:
            # ------------------------------------------------
            # WebDriver 설정
            # ------------------------------------------------
            options = webdriver.ChromeOptions()
            options.add_argument("--headless")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--window-size=1920,1080")

            driver = webdriver.Chrome(
                service=Service(ChromeDriverManager().install()),
                options=options
            )

            wait = WebDriverWait(driver, 15)

            # ------------------------------------------------
            # 메인 페이지 접속
            # ------------------------------------------------
            base_url = "https://nhuf.molit.go.kr/FP/FP05/FP0502/FP05020701.jsp"
            driver.get(base_url)

            wait.until(EC.presence_of_element_located((By.ID, "lnb")))
            lnb_section = driver.find_element(By.ID, "lnb")

            main_lis = lnb_section.find_elements(By.CSS_SELECTOR, "ul > li")

            target_li = None
            for li in main_lis:
                if "주택전세자금대출" in li.text:
                    target_li = li
                    break

            if not target_li:
                logging.error("주택전세자금대출 메뉴를 찾지 못함")
                return

            exclude_titles = ["전세금안심대출보증", "이의제기 처리방법"]
            sub_item_links = []

            sub_lis = target_li.find_elements(By.CSS_SELECTOR, "ul > li > a")
            for sub_a in sub_lis:
                title = sub_a.text.strip()
                href = sub_a.get_attribute("href")
                if title and title not in exclude_titles:
                    sub_item_links.append((title, href))

            # ------------------------------------------------
            # 상세 페이지 크롤링
            # ------------------------------------------------
            for title, href in sub_item_links:
                logging.info(f"Start crawling: {title}")
                driver.get(href)

                try:
                    wait.until(
                        EC.presence_of_element_located(
                            (By.CSS_SELECTOR, "div.cnt")
                        )
                    )
                except Exception:
                    logging.warning(f"Page load failed: {title}")
                    continue

                # subject
                try:
                    subject = driver.find_element(
                        By.CSS_SELECTOR, "div.cnt > p.info"
                    ).text.strip()
                except Exception:
                    subject = ""

                record = {
                    "title": title,
                    "subject": subject,
                    "loan_target": "",
                    "loan_rate": "",
                    "loan_limit": "",
                    "loan_period": ""
                }

                items = driver.find_elements(By.CSS_SELECTOR, "div.cnt ul li")
                for item in items:
                    try:
                        key = item.find_element(By.CSS_SELECTOR, "span.tit").text.strip()
                        val = item.find_element(By.CSS_SELECTOR, "span.txt").text.strip()

                        if "대출대상" in key:
                            record["loan_target"] = val
                        elif "대출금리" in key:
                            record["loan_rate"] = val
                        elif "대출한도" in key:
                            record["loan_limit"] = val
                        elif "대출기간" in key:
                            record["loan_period"] = val
                    except Exception:
                        continue

                all_data.append(record)
                logging.info(f"Finished crawling: {title}")

        finally:
            if driver:
                driver.quit()

        # ------------------------------------------------
        # DB 저장
        # ------------------------------------------------
        try:
            db.session.query(LoanCrawling).delete()
            db.session.commit()

            db.session.bulk_insert_mappings(LoanCrawling, all_data)
            db.session.commit()

            logging.info(f"Saved {len(all_data)} items to loan_crawling table")

        except Exception:
            db.session.rollback()
            logging.error("Failed to save housing loan data", exc_info=True)

        logging.info("Housing Loan Crawling finished")


if __name__ == "__main__":
    run_loan_crawling()
