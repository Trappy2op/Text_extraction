
# imported neccesaries librarries 



import streamlit as st
import ollama
from PIL import Image
import base64
import os
import json
import re
from datetime import datetime

# here setup web page for app


st.markdown("""
<style>

/* 
   MAIN APP BACKGROUND
 */
.stApp {
    background-color: #f4f6f9;   /* dashboard light gray */
    color: #2c3e50;
}

/* 
   SIDEBAR
 */
section[data-testid="stSidebar"] {
    background-color: #ffffff;
    border-right: 1px solid #e5e7eb;
}

/* 
   HEADERS
 */
h1, h2, h3, h4, h5, h6 {
    color: #1f2937;
    font-weight: 600;
}

/* 
   TEXT
 */
p, span, label {
    color: #374151;
}

/* 
   BUTTONS
 */
.stButton > button {
    background-color: #3b82f6;   /* dashboard blue */
    color: white;
    border-radius: 6px;
    border: none;
    padding: 0.5em 1.2em;
}

.stButton > button:hover {
    background-color: #2563eb;
}

/* Primary button */
button[kind="primary"] {
    background-color: #10b981 !important; /* green action */
    color: white !important;
}

/* 
   SELECTBOX / INPUTS
 */
div[data-baseweb="select"] > div,
input {
    background-color: #ffffff !important;
    color: #111827 !important;
    border: 1px solid #d1d5db;
    border-radius: 6px;
}

/* 
   FILE UPLOADER
 */
div[data-testid="stFileUploader"] {
    background-color: #ffffff;
    border: 1px dashed #cbd5e1;
    border-radius: 8px;
}

/* 
   ALERTS
 */
div[data-testid="stAlert"] {
    background-color: #ffffff;
    border-left: 5px solid #3b82f6;
    color: #1f2937;
}

/* 
   TABLES / JSON
 */
pre, code {
    background-color: #f9fafb;
    color: #111827;
    border: 1px solid #e5e7eb;
    border-radius: 6px;
}

/* 
   SEPARATORS
 */
hr {
    border: 1px solid #e5e7eb;
}

/* 
   FOOTER
 */
footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)







st.set_page_config(
    page_title="✍️ Handwritten Text Extractor",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 
# Helper function
# 


def extract_json_from_text(text):
    """Extract JSON from LLM response."""
    match = re.search(r"```json(.*?)```", text, re.DOTALL)
    if match:
        json_str = match.group(1).strip()
    else:
        match = re.search(r"(\{.*\})", text, re.DOTALL)
        if not match:
            return None
        json_str = match.group(1)

    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        return None

# 
# Header with logo
# 
image_path = os.path.join(os.getcwd(), "logo.png")

if os.path.exists(image_path):
    with open(image_path, "rb") as img_file:
        st.markdown(
            """
            <div style="display: flex; align-items: center;">
                <img src="data:image/png;base64,{}" width="110" style="margin-right: 20px;">
                <h1 style="font-size:50px; font-weight:bold; margin:0;">
                    Handwritten Text Extractor
                </h1>
            </div>
            """.format(base64.b64encode(img_file.read()).decode()),
            unsafe_allow_html=True
        )
else:
    st.error("Image 'logo.png' not found in the current directory.")

# 
# Clear button
# 
col1, col2 = st.columns([6, 1])
with col2:
    if st.button("Clear 🗑️"):
        st.session_state.pop("ocr_result", None)
        st.rerun()

st.markdown(
    '<p style="margin-top: -20px;">Extract structured text from images!</p>',
    unsafe_allow_html=True
)

st.markdown("---")

#
# Sidebar
# 
with st.sidebar:
    st.image("logo.png", width=150)
    st.header("Upload Image")

    # ✅ Model selection
    selected_model = st.selectbox(
        "Select Gemma Model",
        options=["gemma3:4b", "gemma3:12b"],
        index=0,
        help="4B = Faster | 12B = More accurate"
    )

    st.caption(f"🧠 Active Model: **{selected_model}**")

    uploaded_file = st.file_uploader(
        "Choose an image...",
        type=["png", "jpg", "jpeg"]
    )

    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption="Uploaded Image")

        if st.button("Extract Text 🔍", type="primary"):
            with st.spinner("Processing image..."):
                try:
                    response = ollama.chat(
                        model=selected_model,
                        messages=[{
                            "role": "user",
                            "content": (
                                "Please analyze this image and extract all the text. "
                                "Provide output in table format AND JSON format. "
                                "Return clean, structured JSON."
                            ),
                            "images": [uploaded_file.getvalue()]
                        }]
                    )

                    result_text = response.message.content
                    st.session_state["ocr_result"] = result_text

                    # 
                    # JSON handling
                    #
                    json_data = extract_json_from_text(result_text)

                    if json_data:
                        output_dir = "extracted_json"
                        os.makedirs(output_dir, exist_ok=True)

                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        json_filename = f"ocr_output_{timestamp}.json"
                        json_path = os.path.join(output_dir, json_filename)

                        with open(json_path, "w", encoding="utf-8") as f:
                            json.dump(json_data, f, indent=4, ensure_ascii=False)

                        st.success(f"✅ JSON saved successfully at: `{json_path}`")
                    else:
                        st.warning("⚠️ No valid JSON found in the model output.")

                except Exception as e:
                    st.error(f"❌ Error processing image: {str(e)}")




if "ocr_result" in st.session_state:
    st.markdown(st.session_state["ocr_result"])
else:
    st.info("Upload an image and click **Extract Text** to see the results here.")

# 
# Footer
# 
st.markdown("---")
st.markdown(
    'Developed By <a href="https://coreehs.com/" target="_blank"><b>Core EHS</b></a> 🌐',
    unsafe_allow_html=True
)
