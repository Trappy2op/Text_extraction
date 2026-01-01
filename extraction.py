import streamlit as st
import ollama
from PIL import Image
import os
import json
import time
from jiwer import cer

# CONFIG
st.set_page_config(page_title="Handwritten Text Extractor", layout="wide")

GROUND_TRUTH_FILE = "ground_truth.json"
IMAGE_DIR = "images"

# METRIC FUNCTIONS

def exact_match_rate(gt, pred):
    return 1 if gt.strip() == pred.strip() else 0

def hallucination_rate(gt, pred):
    gt_words = set(gt.split())
    pred_words = set(pred.split())
    hallucinated = pred_words - gt_words
    return len(hallucinated) / max(len(pred_words), 1)

def field_extraction_accuracy(gt_fields, predicted_text):
    if not gt_fields:  # empty dict
        return None  # or 0.0 if you prefer

    correct = 0
    for _, value in gt_fields.items():
        if value and value in predicted_text:
            correct += 1

    return correct / len(gt_fields)

# LOAD GROUND TRUTH

with open(GROUND_TRUTH_FILE, "r") as f:
    ground_truth_data = json.load(f)

# UI

st.title("✍️ Handwritten Text Extractor ")

uploaded_file = st.file_uploader("Upload image", type=["png", "jpg", "jpeg"])

if uploaded_file:
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Image", width=400)

    if st.button("Extract & Evaluate"):
        with st.spinner("Running OCR and evaluating..."):
            start_time = time.time()

            response = ollama.chat(
                model="gemma3:12b",
                messages=[{
                    "role": "user",
                    "content": """Analyze the image and extract all text from an image give me output in table and json.""" ,
                    "images": [uploaded_file.getvalue()]
                }]
            )

            latency = time.time() - start_time
            predicted_text = response.message.content.strip()

            st.subheader("📄 Extracted Text")
            st.markdown(predicted_text)
            
            # FIND GROUND TRUTH
            filename = uploaded_file.name
            gt_entry = next((x for x in ground_truth_data if x["image"] == filename), None)

            if gt_entry:
                gt_text = ""
                gt_fields = {}

                for idx, row in enumerate(gt_entry["rows"]):
                    gt_text += (
                         f"{row.get('name', '')} "
                         f"{row.get('designation', '')} "
                         f"{row.get('employee_id', '')}\n"
                   )
                    gt_fields[f"row_{idx}_name"] = row.get("name", "")
                    gt_fields[f"row_{idx}_designation"] = row.get("designation", "")
                    gt_fields[f"row_{idx}_employee_id"] = row.get("employee_id", "")

                # METRICS
                cer_score = cer(gt_text, predicted_text)
                emr_score = exact_match_rate(gt_text, predicted_text)
                hallucination = hallucination_rate(gt_text, predicted_text)
                field_acc = field_extraction_accuracy(gt_fields, predicted_text)

                st.subheader("📊 Accuracy Metrics")

                col1, col2 = st.columns(2)

                with col1:
                    st.metric("CER (↓ better)", f"{cer_score:.2%}")
                    st.metric("Exact Match Rate", f"{emr_score * 100:.1f}%")

                with col2:
                    if field_acc is not None:
                        st.metric("Field Extraction Accuracy", f"{field_acc * 100:.1f}%")
                    else:
                        st.metric("Field Extraction Accuracy", "N/A")
                        st.metric("Hallucination Rate", f"{hallucination * 100:.1f}%")

                st.subheader("⚡ Performance")
                st.write(f"Latency: **{latency:.2f} seconds**")

            else:
                st.warning("No ground truth found for this image. Metrics skipped.")