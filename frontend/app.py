import os
import json
import requests
import streamlit as st

st.set_page_config(page_title="OmniSense UI", page_icon="🧠", layout="centered")

st.title("OmniSense: Cognitive Second Brain")

backend_url = st.sidebar.text_input(
    "Backend URL",
    os.getenv("OMNISENSE_BACKEND_URL", "http://127.0.0.1:8000"),
)

st.sidebar.markdown("Health check:")
if st.sidebar.button("Ping"):
    try:
        r = requests.get(f"{backend_url}/health", timeout=8)
        st.sidebar.success(r.json())
    except Exception as e:
        st.sidebar.error(f"Health check failed: {e}")

st.subheader("Analyze an image with a prompt")
image_file = st.file_uploader("Upload an image", type=["png", "jpg", "jpeg", "webp"])
prompt = st.text_area("Prompt (optional)", "What should I know about this scene? Provide structured JSON.")

if st.button("Analyze"):
    if not image_file:
        st.warning("Please upload an image first.")
    else:
        try:
            files = {"image": (image_file.name, image_file.getvalue(), image_file.type)}
            data = {"prompt": prompt}
            with st.spinner("Sending to OmniSense backend..."):
                resp = requests.post(f"{backend_url}/api/analyze-image", files=files, data=data, timeout=60)
            resp.raise_for_status()
            payload = resp.json()
            st.success("Response received")
            st.code(json.dumps(payload, indent=2), language="json")
        except Exception as e:
            st.error(f"Request failed: {e}")
