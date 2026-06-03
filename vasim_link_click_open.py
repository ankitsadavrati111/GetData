import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import WebDriverException
import time
import os

# === CONFIG ===
CSV_PATH = "vasim_link.csv"   # <-- change this to your CSV file
LINK_COLUMN = "link"                     # <-- change if column name differs
LOG_FILE = "open_links_log.txt"

# === SETUP HEADLESS CHROME ===
options = Options()
options.add_argument("--headless=new")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")

service = Service()  # auto-detects chromedriver if on PATH
driver = webdriver.Chrome(service=service, options=options)

# === READ CSV ===
df = pd.read_csv(CSV_PATH)
links = df[LINK_COLUMN].dropna().tolist()

# === LOG FILE INIT ===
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
        time.sleep(0.5)  # just open for 0.5 sec then close next
        with open(LOG_FILE, "a", encoding="utf-8") as log:
            log.write(f"[OK] {i}: {url}\n")
        success += 1
    except WebDriverException as e:
        with open(LOG_FILE, "a", encoding="utf-8") as log:
            log.write(f"[FAIL] {i}: {url} - {e}\n")
        fail += 1

driver.quit()

with open(LOG_FILE, "a", encoding="utf-8") as log:
    log.write(f"\nCompleted: {success} success, {fail} failed\n")

print(f"✅ Done! {success} succeeded, {fail} failed. Check log: {LOG_FILE}")
