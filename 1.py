import os
import time
import re
import csv
import requests
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from datetime import datetime

# ================= CONFIG =================
CSV_FILE = "order_ids_part_1.csv"   # column: id
DOWNLOAD_DIR = os.path.abspath("pdfs")
SELENIUM_PROFILE = r"C:\selenium_profile"

PDF_URL = "https://www.mobilesentrix.com/MS/order_pdf.php?order_id={}"

LOG_FILE = "fast_download_log.txt"
RESULT_CSV = "fast_download_result.csv"
# ========================================

os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# ---------- LOG ----------
def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")

# ---------- STEP 1: START CHROME ONCE ----------
options = Options()
options.add_argument(f"--user-data-dir={SELENIUM_PROFILE}")
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_argument("--start-maximized")

driver = webdriver.Chrome(options=options)
driver.get("https://www.mobilesentrix.com/")
time.sleep(5)

log("Chrome started – extracting cookies")

# ---------- STEP 2: EXTRACT COOKIES ----------
session = requests.Session()

for cookie in driver.get_cookies():
    session.cookies.set(cookie["name"], cookie["value"])

driver.quit()
log("Cookies captured – Selenium closed")

# ---------- STEP 3: READ IDS ----------
df = pd.read_csv(CSV_FILE)
ids = df["id"].astype(str).tolist()
log(f"Total IDs: {len(ids)}")

results = []

# ---------- STEP 4: FAST DOWNLOAD LOOP ----------
for idx, order_id in enumerate(ids, 1):
    try:
        url = PDF_URL.format(order_id)
        response = session.get(url, timeout=20)

        if response.status_code == 200 and "application/pdf" in response.headers.get("Content-Type", ""):

            # 🔑 Extract filename from headers
            content_disp = response.headers.get("Content-Disposition", "")
            filename = None

            if "filename=" in content_disp:
                filename = re.findall('filename="?([^"]+)"?', content_disp)[0]
            else:
                # fallback filename
                filename = f"{order_id}.pdf"

            file_path = os.path.join(DOWNLOAD_DIR, filename)

            with open(file_path, "wb") as f:
                f.write(response.content)

            log(f"✅ {idx}/{len(ids)} Downloaded {order_id} → {filename}")
            results.append([order_id, "DOWNLOADED", filename])

        else:
            log(f"❌ {idx}/{len(ids)} Failed {order_id} | Status {response.status_code}")
            results.append([order_id, "FAILED", ""])

    except Exception as e:
        log(f"🔥 ERROR {order_id} : {str(e)}")
        results.append([order_id, "ERROR", ""])