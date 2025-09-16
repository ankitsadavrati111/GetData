import csv
import requests
import logging
import time

# Configure logging
logging.basicConfig(filename="csv_upload.log", level=logging.INFO,
                    format="%(asctime)s - %(levelname)s - %(message)s")

# API details
API_URL = "https://www.mobilesentrix.com/MS/createproductra.php"
BATCH_SIZE = 50  # Keep batch size at 50
CSV_FILE = "ra_sync.csv"  # Path to your CSV file
MAX_RETRIES = 3  # Number of retry attempts for failed requests
INITIAL_BACKOFF = 5  # Initial wait time in seconds


def read_csv_ids(csv_file):
    """Read entity IDs from a CSV file and remove BOM if present."""
    entity_ids = []
    try:
        with open(csv_file, newline='', encoding='utf-8-sig') as file:
            reader = csv.reader(file)
            for row in reader:
                if row:
                    entity_id = row[0].strip()  # Strip spaces/newlines
                    entity_ids.append(entity_id)
    except Exception as e:
        logging.error(f"Error reading CSV file: {e}")
    return entity_ids


def send_batch(batch):
    """Send a batch of IDs to the API using GET request with retries."""
    ids_param = ",".join(batch)
    url = f"{API_URL}?id={ids_param}"

    retries = 0
    backoff = INITIAL_BACKOFF  # Start with 5 seconds

    while retries < MAX_RETRIES:
        try:
            response = requests.get(url, timeout=120)  # Increase timeout to 120 seconds

            if response.status_code == 200:
                logging.info(f"Batch uploaded successfully: {batch}")
                return True  # Success, no need to retry

            else:
                logging.error(f"Batch failed (Attempt {retries + 1}): {response.status_code} - {response.text}")

        except requests.exceptions.RequestException as e:
            logging.error(f"Timeout/Error (Attempt {retries + 1}): {e}")

        retries += 1
        time.sleep(backoff)  # Wait before retrying
        backoff *= 2  # Exponential backoff (5s → 10s → 20s)

    logging.error(f"Batch failed after {MAX_RETRIES} retries: {batch}")
    return False


def send_to_api(entity_ids):
    """Send entity IDs in batches with retry mechanism."""
    for i in range(0, len(entity_ids), BATCH_SIZE):
        batch = entity_ids[i:i + BATCH_SIZE]
        success = send_batch(batch)

        if success:
            time.sleep(10)  # Small delay before next batch to avoid server overload


def main():
    entity_ids = read_csv_ids(CSV_FILE)
    if entity_ids:
        logging.info(f"Total IDs fetched from CSV: {len(entity_ids)}")
        send_to_api(entity_ids)
    else:
        logging.info("No IDs found in CSV file.")


if __name__ == "__main__":
    main()
