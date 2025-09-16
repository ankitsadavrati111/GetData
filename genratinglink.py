import pymysql
import requests
import logging
import time

# Configure logging
logging.basicConfig(filename="automation.log", level=logging.INFO,
                    format="%(asctime)s - %(levelname)s - %(message)s")

# MySQL database connection details
DB_CONFIG = {
    "host": "65.2.157.190",
    "port": 6033,
    "user": "ms_dev_ro",
    "password": "SGpw4c8y#H&EYkPWB1g",
    "database": "mobilesentrix_dev",
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor
}

# API details
API_URL = "https://dev.mobilesentrix.com/MS/updateUsWarehouse.php"
BATCH_SIZE = 50
UPDATED_AFTER = "DATE_SUB(NOW(), INTERVAL 1 DAY)"


def fetch_entity_ids(offset):
    """Fetch entity IDs from the database with dynamic offset."""
    try:
        conn = pymysql.connect(**DB_CONFIG)
        with conn.cursor() as cursor:
            query = f"""
            SELECT `entity_id` FROM `catalog_product_entity`
            WHERE `updated_at` >= '{UPDATED_AFTER}'
            LIMIT {BATCH_SIZE} OFFSET {offset};
            """
            cursor.execute(query)
            results = cursor.fetchall()
            return [str(row["entity_id"]) for row in results]
    except Exception as e:
        logging.error(f"Error fetching data: {e}")
        return []
    finally:
        conn.close()


def send_to_api(entity_ids):
    """Send entity IDs in batches to the API and verify response."""
    try:
        response = requests.post(API_URL, json={"entity_ids": entity_ids})
        if response.status_code == 200:
            logging.info(f"Batch uploaded successfully: {entity_ids}")
        else:
            logging.error(f"Batch failed: {response.text}")
    except Exception as e:
        logging.error(f"Error sending batch: {e}")


def main():
    offset = 0
    while True:
        logging.info("Running the update script...")
        entity_ids = fetch_entity_ids(offset)
        if entity_ids:
            logging.info(f"Total IDs fetched: {len(entity_ids)} from offset {offset}")
            send_to_api(entity_ids)
            offset += BATCH_SIZE  # Increase offset dynamically
        else:
            logging.info("No more updates found. Stopping execution for this hour.")
            return  # Stop execution for this hour

        time.sleep(2)  # Optional small delay between batches


if __name__ == "__main__":
    main()