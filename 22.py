import pdfplumber
import re
import os

PDF_FOLDER = "pdfs_00"   # 🔹 CHANGE THIS PATH

def extract_order_and_total(pdf_path):
    text = ""

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

    order_match = re.search(r"Order Number\s+(\d+)", text)
    total_match = re.search(r"Grand Total:\s*\$([\d,]+\.\d{2})", text)

    if not order_match or not total_match:
        return None, None

    return order_match.group(1), total_match.group(1)


for file_name in os.listdir(PDF_FOLDER):
    if not file_name.lower().endswith(".pdf"):
        continue

    old_path = os.path.join(PDF_FOLDER, file_name)

    try:
        order_id, total = extract_order_and_total(old_path)

        if not order_id or not total:
            print(f"❌ Skipped (data missing): {file_name}")
            continue

        new_name = f"Sales Order - {order_id} - ${total}.pdf"
        new_path = os.path.join(PDF_FOLDER, new_name)

        # Prevent overwrite
        if os.path.exists(new_path):
            print(f"⚠️ Already exists: {new_name}")
            continue

        os.rename(old_path, new_path)
        print(f"✅ Renamed: {new_name}")

    except Exception as e:
        print(f"🔥 Error processing {file_name}: {e}")
