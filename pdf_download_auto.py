import csv
import requests
import logging
import time
import os

# ================= CONFIG =================
API_URL = "https://mobilesentrix.com/MS/order_pdf.php"
CSV_FILE = "US eu_customer Order.csv"
DOWNLOAD_DIR = "downloaded_pdfs"

BATCH_SIZE = 100          # Logical batching (NOT API batching)
REQUEST_DELAY = 1.5       # Delay between requests
MAX_RETRIES = 3           # Retry attempts per ID
RETRY_DELAY = 5           # Delay between retries

# =========================================

os.makedirs(DOWNLOAD_DIR, exist_ok=True)

logging.basicConfig(
    filename="pdf_batch_download.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def read_csv_ids(csv_file):
    """Read entity IDs from CSV and remove BOM"""
    ids = []
    try:
        with open(csv_file, newline='', encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            for row in reader:
                if row and row[0].strip():
                    ids.append(row[0].strip())
    except Exception as e:
        logging.error(f"CSV read error: {e}")
    return ids

def pdf_exists(entity_id):
    """Check if PDF already downloaded"""
    return os.path.exists(os.path.join(DOWNLOAD_DIR, f"{entity_id}.pdf"))

def download_pdf(entity_id):
    """Download PDF with retry mechanism"""
    url = f"{API_URL}?id={entity_id}"

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.get(url, timeout=40)

            if response.status_code == 200:
                content_type = response.headers.get("Content-Type", "").lower()

                if "pdf" in content_type:
                    file_path = os.path.join(DOWNLOAD_DIR, f"{entity_id}.pdf")
                    with open(file_path, "wb") as f:
                        f.write(response.content)

                    logging.info(f"Downloaded PDF: {entity_id}")
                    print(f"✔ Downloaded {entity_id}.pdf")
                    return True

                else:
                    logging.warning(f"Non-PDF response for ID {entity_id}")
            else:
                logging.warning(
                    f"Attempt {attempt}: Failed for ID {entity_id} | "
                    f"Status {response.status_code}"
                )

        except Exception as e:
            logging.error(f"Attempt {attempt}: Error for ID {entity_id}: {e}")

        if attempt < MAX_RETRIES:
            time.sleep(RETRY_DELAY)

    logging.error(f"❌ All retries failed for ID {entity_id}")
    return False

def process_batches(entity_ids):
    total = len(entity_ids)
    failed_ids = []

    for i in range(0, total, BATCH_SIZE):
        batch = entity_ids[i:i + BATCH_SIZE]
        batch_no = (i // BATCH_SIZE) + 1

        logging.info(f"Starting batch {batch_no}")
        print(f"\n🔹 Batch {batch_no} ({len(batch)} IDs)")

        for index, entity_id in enumerate(batch, start=1):
            if pdf_exists(entity_id):
                print(f"⏩ Skipped (exists): {entity_id}")
                continue

            success = download_pdf(entity_id)
            if not success:
                failed_ids.append(entity_id)

            time.sleep(REQUEST_DELAY)

    if failed_ids:
        with open("failed_ids.csv", "w", newline="") as f:
            writer = csv.writer(f)
            for fid in failed_ids:
                writer.writerow([fid])

        logging.error(f"Total failed IDs: {len(failed_ids)}")
        print(f"\n⚠ Failed IDs saved to failed_ids.csv")

def main():
    ids = read_csv_ids(CSV_FILE)

    if not ids:
        logging.info("No IDs found.")
        print("No IDs found in CSV.")
        return

    logging.info(f"Total IDs loaded: {len(ids)}")
    print(f"Total IDs: {len(ids)}")

    process_batches(ids)

if __name__ == "__main__":
    main()
