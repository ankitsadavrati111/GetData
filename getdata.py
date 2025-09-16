import pymysql

# Establish connection to MySQL database using PyMySQL
conn = pymysql.connect(
    host="65.2.157.190",
    port=6033,  # Change if needed
    user="ms_dev_ro",
    password="SGpw4c8y#H&EYkPWB1g",
    database="mobilesentrix_dev",
    charset="utf8mb4",
    cursorclass=pymysql.cursors.DictCursor  # Returns results as dictionaries
)

try:
    # Create a cursor object
    with conn.cursor() as cursor:
        # Define the SQL query
        query = """
        SELECT `entity_id` FROM `catalog_product_entity` WHERE `updated_at` >= '2025-03-17 16:00:00' LIMIT 50
        """

        # Execute the query
        cursor.execute(query)

        # Fetch all results
        results = cursor.fetchall()

        # Print the data
        for row in results:
            print(row)

finally:
    # Close the connection
    conn.close()
