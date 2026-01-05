# ============================================================
# File: app/services/policy_crawler.py
# ============================================================

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

from app.db import db
from app.models.policy import Policy

import time
import logging

# ------------------------------------------------------------
# Logging 설정
# ------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)


def run_policy_crawling():
    logging.info("Policy crawling started")

    driver = None
    all_data = []

    try:
        # ----------------------------------------------------
        # Chrome Driver 설정
        # ----------------------------------------------------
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

        # ----------------------------------------------------
        # 페이지 접속
        # ----------------------------------------------------
        url = "https://www.myhome.go.kr/hws/portal/cont/selectYouthPolicyLocalHousWlfareBussView.do"
        driver.get(url)

        wait.until(EC.presence_of_element_located((By.ID, "brtcCode")))
        Select(driver.find_element(By.ID, "brtcCode")).select_by_value("11")
        driver.find_element(By.CLASS_NAME, "btn_search").click()

        wait.until(EC.presence_of_element_located((By.ID, "resultList")))
        time.sleep(0.5)

        # ----------------------------------------------------
        # 페이지 수 확인
        # ----------------------------------------------------
        pagination_links = driver.find_elements(By.CSS_SELECTOR, "#pagination li a")
        total_pages = len(pagination_links) if pagination_links else 1

        label_map = {
            "지원내용": "support_details",
            "대상구분": "target_type",
            "사업구분": "business_type",
            "소득기준": "income_criteria",
            "자산기준": "asset_criteria",
            "연령기준": "age_criteria",
            "사업주체": "implementing_agency",
            "문의처": "contact_department",
            "전화번호": "contact_number",
            "홈페이지": "homepage_url",
        }

        # ----------------------------------------------------
        # 크롤링
        # ----------------------------------------------------
        for page in range(1, total_pages + 1):
            logging.info(f"Crawling page {page}")
            driver.execute_script(f"fnWlfareBussList('{page}')")
            time.sleep(1)

            title_elems = driver.find_elements(By.CSS_SELECTOR, "#resultList p.title")

            for title_elem in title_elems:
                try:
                    title_text = title_elem.text.strip()
                    driver.execute_script("arguments[0].click();", title_elem)

                    wait.until(EC.visibility_of_element_located((By.ID, "detailPage")))
                    time.sleep(0.3)

                    row = {v: "" for v in label_map.values()}
                    row["title"] = title_text

                    li_elements = driver.find_elements(
                        By.CSS_SELECTOR, "#detailPage .modal-content ul li"
                    )

                    for li in li_elements:
                        try:
                            label = li.find_element(
                                By.CSS_SELECTOR, "div.box.fl-l span"
                            ).text.strip()
                        except Exception:
                            continue

                        value_text = ""
                        href_val = ""

                        try:
                            a = li.find_element(By.CSS_SELECTOR, "div.box.fl-r a")
                            href_val = a.get_attribute("href") or ""
                            value_text = a.text.strip() or ""
                        except Exception:
                            try:
                                value_text = li.find_element(
                                    By.CSS_SELECTOR, "div.box.fl-r"
                                ).text.strip()
                            except Exception:
                                pass

                        if label in label_map:
                            col = label_map[label]
                            row[col] = href_val if label == "홈페이지" else value_text

                    all_data.append(row)

                    try:
                        driver.execute_script("fnClosePopup();")
                        wait.until(EC.invisibility_of_element_located((By.ID, "detailPage")))
                    except Exception:
                        pass

                except Exception as e:
                    logging.warning(f"Failed item: {e}")
                    try:
                        driver.execute_script("fnClosePopup();")
                    except Exception:
                        pass
                    continue

    finally:
        if driver:
            driver.quit()

    # --------------------------------------------------------
    # DB 저장
    # --------------------------------------------------------
    try:
        db.session.query(Policy).delete()
        db.session.commit()

        db.session.bulk_insert_mappings(Policy, all_data)
        db.session.commit()

        logging.info(f"Saved {len(all_data)} policy items to DB")

    except Exception:
        db.session.rollback()
        logging.exception("Policy DB insert failed")

    logging.info("Policy crawling finished")
