import pandas as pd
import os
from datetime import datetime

OUTPUT_DIR = "extracted_files"

def json_to_excel(json_data: dict):
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    excel_path = os.path.join(
        OUTPUT_DIR,
        f"ocr_output_{timestamp}.xlsx"
    )

    # Convert JSON to tabular format
    if isinstance(json_data, dict):
        df = pd.json_normalize(json_data)
    else:
        df = pd.DataFrame(json_data)

    df.to_excel(excel_path, index=False)
    return excel_path
