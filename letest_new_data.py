import csv
import requests
import logging
import time
import random

# Configure logging
logging.basicConfig(filename="csv_upload.log", level=logging.INFO,
                    format="%(asctime)s - %(levelname)s - %(message)s")

# API details
API_URL = "https://www.mobilesentrix.com/MS/updateUsWarehouse.php"
BATCH_SIZE = 10  # Try small batch size to avoid timeout
CSV_FILE = "Ids.csv"  # Path to your CSV file
MAX_RETRIES = 3  # Maximum retry attempts
DELAY_RANGE = (5, 10)  # Delay range between batches

def read_csv_ids(csv_file):
    """Read entity IDs from a CSV file and remove BOM if present."""
    entity_ids = []
    try:
        with open(csv_file, newline='', encoding='utf-8-sig') as file:
            reader = csv.reader(file)
            for row in reader:
                if row:
                    entity_id = row[0].strip()
                    entity_ids.append(entity_id)
    except Exception as e:
        logging.error(f"Error reading CSV file: {e}")
    return entity_ids

def send_to_api(batch, batch_number):
    """Send a batch of entity IDs to the API with retries and backoff."""
    ids_param = ",".join(batch)
    url = f"{API_URL}?id={ids_param}"
    logging.info(f"Sending Batch {batch_number} to URL: {url}")

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.get(url, timeout=30)  # Longer timeout
            if response.status_code == 200:
                logging.info(f"Batch {batch_number} uploaded successfully: {batch}")
                return True
            else:
                logging.error(f"Batch {batch_number} failed (Attempt {attempt}): HTTP {response.status_code} - {response.text}")
        except requests.RequestException as e:
            logging.error(f"Batch {batch_number} request error (Attempt {attempt}): {e}")

        wait_time = random.randint(5 * attempt, 10 * attempt)
        logging.info(f"Retrying Batch {batch_number} in {wait_time} seconds...")
        time.sleep(wait_time)

    logging.error(f"Batch {batch_number} permanently failed after {MAX_RETRIES} attempts.")
    return False

def main():
    entity_ids = read_csv_ids(CSV_FILE)
    if not entity_ids:
        logging.info("No IDs found in CSV file.")
        return

    logging.info(f"Total IDs fetched from CSV: {len(entity_ids)}")

    for i in range(0, len(entity_ids), BATCH_SIZE):
        batch = entity_ids[i:i + BATCH_SIZE]
        batch_number = i // BATCH_SIZE + 1
        send_to_api(batch, batch_number)
        time.sleep(random.randint(*DELAY_RANGE))  # Respectful delay

    logging.info("All batches processed.")

if __name__ == "__main__":
    main()
