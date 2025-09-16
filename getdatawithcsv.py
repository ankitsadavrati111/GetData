import csv
import requests
import logging
import time

# Configure logging
logging.basicConfig(filename="csv2_upload.log", level=logging.INFO,
                    format="%(asctime)s - %(levelname)s - %(message)s")

# API details
API_URL = "https://www.mobilesentrix.com/MS/updateGroupingProduct.php"
BATCH_SIZE = 1000  # Number of IDs per request
CSV_FILE = "US_RepairTools_PID.csv"  # Change to your CSV file path

def read_csv_ids(csv_file):
    """Read entity IDs from a CSV file and remove BOM if present."""
    entity_ids = []
    try:
        with open(csv_file, newline='', encoding='utf-8-sig') as file:  # Use utf-8-sig to remove BOM
            reader = csv.reader(file)
            for row in reader:
                if row:
                    entity_id = row[0].strip()  # Strip spaces/newlines
                    entity_ids.append(entity_id)
    except Exception as e:
        logging.error(f"Error reading csv file: {e}")
    return entity_ids

def send_to_api(entity_ids):
    """Send entity IDs in batches to the API using GET request."""
    for i in range(0, len(entity_ids), BATCH_SIZE):
        batch = entity_ids[i:i + BATCH_SIZE]
        ids_param = ",".join(batch)  # Convert list to comma-separated string
        url = f"{API_URL}?productIDs={ids_param}"  # Append IDs to URL
        try:
            response = requests.get(url)
            if response.status_code == 200:
                logging.info(f"Batch {i // BATCH_SIZE + 1} uploaded successfully: {batch}")
            else:
                logging.error(f"Batch {i // BATCH_SIZE + 1} failed: {response.text}")
        except Exception as e:
            logging.error(f"Error sending batch {i // BATCH_SIZE + 1}: {e}")
        time.sleep(10)  # Optional delay to avoid rate limits

def main():
    entity_ids = read_csv_ids(CSV_FILE)
    if entity_ids:
        logging.info(f"Total IDs fetched from csv: {len(entity_ids)}")
        send_to_api(entity_ids)
    else:
        logging.info("No IDs found in csv file.")

if __name__ == "__main__":
    main()
