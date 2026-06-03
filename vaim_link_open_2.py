import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import WebDriverException, TimeoutException
import time
import os

# === CONFIG ===
CSV_PATH = "vasim_link.csv"   # change this
LINK_COLUMN = "link"
LOG_FILE = "open_links_log.txt"

# === CHROME SETUP (Headless) ===
options = Options()
options.add_argument("--headless=new")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--ignore-certificate-errors")
options.add_argument("--disable-extensions")

service = Service()  # auto-detect ChromeDriver
driver = webdriver.Chrome(service=service, options=options)

# Reduce page load timeout
driver.set_page_load_timeout(10)  # seconds

# === READ CSV ===
df = pd.read_csv(CSV_PATH)
links = df[LINK_COLUMN].dropna().tolist()

# === INIT LOG ===
if os.path.exists(LOG_FILE):
    os.remove(LOG_FILE)

with open(LOG_FILE, "w", encoding="utf-8") as log:
    log.write(f"Started processing {len(links)} links\n\n")

success = 0
fail = 0

# === MAIN LOOP ===
for i, url in enumerate(links, start=1):
    try:
        driver.get(url)
        time.sleep(0.3)
        with open(LOG_FILE, "a", encoding="utf-8") as log:
            log.write(f"[OK] {i}: {url}\n")
        success += 1
    except (TimeoutException, WebDriverException, Exception) as e:
        with open(LOG_FILE, "a", encoding="utf-8") as log:
            log.write(f"[FAIL] {i}: {url} - {str(e).splitlines()[0]}\n")
        fail += 1
        # continue safely without crash
        continue

driver.quit()

with open(LOG_FILE, "a", encoding="utf-8") as log:
    log.write(f"\nCompleted: {success} success, {fail} failed\n")

print(f"✅ Done! {success} succeeded, {fail} failed. Log saved: {LOG_FILE}")
