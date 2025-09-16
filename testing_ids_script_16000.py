import csv
import requests
import logging
import time
import random
from queue import Queue
from threading import Thread

# Configure logging
logging.basicConfig(filename="csv_upload.log", level=logging.INFO,
                    format="%(asctime)s - %(levelname)s - %(message)s")

# API details
API_URL = "https://www.mobilesentrix.com/MS/updateUsWarehouse.php"
BATCH_SIZE = 10  # Number of IDs per request
CSV_FILE = "Ids.csv"  # Change to your CSV file path
MAX_RETRIES = 3  # Maximum retry attempts for failed requests
THREADS = 3  # Number of concurrent threads
DELAY_RANGE = (5, 15)  # Random delay range to avoid overloading server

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
    """Send a batch of entity IDs to the API with retries and exponential backoff."""
    ids_param = ",".join(batch)
    url = f"{API_URL}?id={ids_param}"

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.get(url, timeout=30)  # Set timeout to avoid hanging requests
            if response.status_code == 200:
                logging.info(f"Batch {batch_number} uploaded successfully: {batch}")
                return True  # Success
            else:
                logging.error(f"Batch {batch_number} failed (Attempt {attempt}): {response.text}")

        except requests.RequestException as e:
            logging.error(f"Batch {batch_number} request error (Attempt {attempt}): {e}")

        wait_time = random.randint(2**attempt, 2**(attempt+1))  # Exponential backoff
        logging.info(f"Retrying batch {batch_number} in {wait_time} seconds...")
        time.sleep(wait_time)

    logging.error(f"Batch {batch_number} permanently failed after {MAX_RETRIES} attempts.")
    return False  # Failure

def worker(queue):
    """Worker function to process the queue with controlled concurrency."""
    while not queue.empty():
        batch_number, batch = queue.get()
        send_to_api(batch, batch_number)
        queue.task_done()
        time.sleep(random.randint(*DELAY_RANGE))  # Random delay between requests

def main():
    entity_ids = read_csv_ids(CSV_FILE)
    if not entity_ids:
        logging.info("No IDs found in CSV file.")
        return

    logging.info(f"Total IDs fetched from CSV: {len(entity_ids)}")

    queue = Queue()
    for i in range(0, len(entity_ids), BATCH_SIZE):
        batch = entity_ids[i:i + BATCH_SIZE]
        queue.put((i // BATCH_SIZE + 1, batch))

    # Start worker threads
    threads = []
    for _ in range(THREADS):
        t = Thread(target=worker, args=(queue,))
        t.start()
        threads.append(t)

    # Wait for all threads to finish
    queue.join()

    logging.info("All batches processed successfully.")

if __name__ == "__main__":
    main()
