import pandas as pd

# Load SKUs from Excel file
excel_file = "DIR_eligible_SKUs_2025-03-21T0600.xlsx"  # Update with the correct file path
df = pd.read_excel(excel_file)

# Convert SKUs to a list
sku_list = df["sku"].dropna().astype(str).tolist()  # Ensure SKUs are strings and remove NaN values

if not sku_list:
    print("No SKUs found in the Excel file!")
    exit()

# Generate SQL query dynamically
sku_placeholder = ', '.join(f"'{sku}'" for sku in sku_list)  # Format SKUs for SQL query
query = f"""
INSERT INTO catalog_product_entity_int (entity_type_id, attribute_id, store_id, entity_id, value)
SELECT 
    4 AS entity_type_id,
    41109 AS attribute_id,
    0 AS store_id,
    cpe.entity_id,
    1 AS value
FROM catalog_product_entity cpe
WHERE cpe.sku IN ({sku_placeholder})
ON DUPLICATE KEY UPDATE value = VALUES(value);
"""

# Save the generated SQL query to a text file
with open("generated_query.sql", "w") as file:
    file.write(query)

# Print confirmation message
print("SQL query saved to generated_query.sql")
