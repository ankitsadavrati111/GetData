import os
import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

CSV_FILE = "US eu_customer Order.csv"
DOWNLOAD_DIR = os.path.abspath("pdfs")
SELENIUM_PROFILE = r"C:\selenium_profile"
PDF_URL = "https://www.mobilesentrix.com/MS/order_pdf.php?order_id={}"

os.makedirs(DOWNLOAD_DIR, exist_ok=True)

options = Options()
options.add_argument(f"--user-data-dir={SELENIUM_PROFILE}")
options.add_argument("--start-maximized")
options.add_argument("--disable-blink-features=AutomationControlled")

prefs = {
    "download.default_directory": DOWNLOAD_DIR,
    "download.prompt_for_download": False,
    "plugins.always_open_pdf_externally": True
}
options.add_experimental_option("prefs", prefs)

driver = webdriver.Chrome(options=options)

print("Selenium profile loaded")
time.sleep(3)

df = pd.read_csv(CSV_FILE)
ids = df["id"].astype(str).tolist()

for i, order_id in enumerate(ids, 1):
    driver.get(PDF_URL.format(order_id))
    print(f"Downloading {order_id} ({i}/{len(ids)})")
    time.sleep(2.5)

time.sleep(60)
driver.quit()
print("DONE")
