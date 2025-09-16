import csv
import requests
import logging
import time

# Configure logging
logging.basicConfig(filename="csv_upload.log", level=logging.INFO,
                    format="%(asctime)s - %(levelname)s - %(message)s")

# API details
API_URL = "https://www.mobilesentrix.com/MS/createproductra.php"
CSV_FILE = "ra_sync.csv"  # Path to your CSV file
MAX_RETRIES = 3  # Number of retry attempts for failed requests
INITIAL_BACKOFF = 5  # Initial wait time in seconds
DELAY_BETWEEN_CALLS = 5  # Delay between successful API calls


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


def send_single_id(entity_id):
    """Send a single ID to the API with retries."""
    url = f"{API_URL}?id={entity_id}"
    retries = 0
    backoff = INITIAL_BACKOFF

    while retries < MAX_RETRIES:
        try:
            response = requests.get(url, timeout=120)

            if response.status_code == 200:
                logging.info(f"Successfully uploaded ID: {entity_id}")
                return True

            else:
                logging.error(f"Failed to upload ID {entity_id} (Attempt {retries + 1}): {response.status_code} - {response.text}")

        except requests.exceptions.RequestException as e:
            logging.error(f"Timeout/Error for ID {entity_id} (Attempt {retries + 1}): {e}")

        retries += 1
        time.sleep(backoff)
        backoff *= 2

    logging.error(f"Failed to upload ID after {MAX_RETRIES} retries: {entity_id}")
    return False


def send_to_api(entity_ids):
    """Send entity IDs one at a time with retry mechanism."""
    for entity_id in entity_ids:
        success = send_single_id(entity_id)
        if success:
            time.sleep(DELAY_BETWEEN_CALLS)


def main():
    entity_ids = read_csv_ids(CSV_FILE)
    if entity_ids:
        logging.info(f"Total IDs fetched from CSV: {len(entity_ids)}")
        send_to_api(entity_ids)
    else:
        logging.info("No IDs found in CSV file.")


if __name__ == "__main__":
    main()
