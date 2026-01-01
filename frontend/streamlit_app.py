import os
import streamlit as st
import requests
import json
import pandas as pd
import io


BACKEND_URL = os.getenv(
    "BACKEND_URL",
    "http://backend:8000/extract/"
)

st.set_page_config("Handwritten OCR", "✍️", layout="wide")
st.title("✍️ Handwritten Text Extractor")

model = st.selectbox("Select Model", ["gemma3:4b", "gemma3:12b"])
file = st.file_uploader("Upload image", ["png", "jpg", "jpeg"])

if file and st.button("Extract"):
    with st.spinner("Processing image..."):
        response = requests.post(
            BACKEND_URL,
            params={"model": model},
            files={"file": file}
        )

        data = response.json()

        if "json" in data:
            st.subheader("📄 Extracted JSON")
            st.json(data["json"])

            # JSON download
            st.download_button(
                label="⬇️ Download JSON",
                data=json.dumps(data["json"], indent=4),
                file_name="ocr_output.json",
                mime="application/json"
            )

            # Excel download (FIXED)
            df = pd.json_normalize(data["json"])
            buffer = io.BytesIO()
            df.to_excel(buffer, index=False)
            buffer.seek(0)

            st.download_button(
                label="⬇️ Download Excel",
                data=buffer,
                file_name="ocr_output.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        else:
            st.warning("No structured JSON detected.")
            st.text(data["raw_text"])
