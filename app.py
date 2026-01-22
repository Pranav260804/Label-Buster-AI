import streamlit as st
import easyocr
import cv2
import numpy as np
from PIL import Image

# --- 1. PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Label-Buster AI",
    page_icon="🛡️",
    layout="centered"
)

# --- 2. CSS FOR "LIVE" VIDEO BACKGROUND ---
# This creates a moving animated gradient that looks like a high-tech video
page_bg_css = """
<style>
@keyframes gradient {
	0% {background-position: 0% 50%;}
	50% {background-position: 100% 50%;}
	100% {background-position: 0% 50%;}
}

.stApp {
    background: linear-gradient(-45deg, #ee7752, #e73c7e, #23a6d5, #23d5ab);
    background-size: 400% 400%;
    animation: gradient 15s ease infinite;
    color: white;
}

/* Make text readable on colorful background */
.stMarkdown, .stTitle, .stHeader {
    text-shadow: 0px 0px 10px rgba(0,0,0,0.5);
}
</style>
"""
st.markdown(page_bg_css, unsafe_allow_html=True)

# --- 3. LOAD AI MODEL (Cached) ---
@st.cache_resource
def load_model():
    return easyocr.Reader(['en'], gpu=False)

reader = load_model()

# --- 4. THE PRO DATABASE ---
RED_FLAGS = {
    "sugar": "⚠️ Added Sugar (Spikes Insulin)",
    "maltodextrin": "⚠️ Maltodextrin (Hidden Sugar)",
    "corn syrup": "⚠️ High Fructose Corn Syrup (Liver Stress)",
    "glucose": "⚠️ Liquid Glucose",
    "palm oil": "⚠️ Palm Oil (Inflammatory Fat)",
    "hydrogenated": "⚠️ Trans Fats (Heart Risk)",
    "margarine": "⚠️ Processed Trans Fat",
    "e621": "⚠️ MSG (Artificial Enhancer)",
    "benzoate": "⚠️ Sodium Benzoate (Preservative)",
    "artificial": "⚠️ Artificial Chemicals"
}

# --- 5. THE APP UI ---
st.title("🛡️ Label-Buster AI")
st.subheader("Your Personal Food Detective")
st.write("Scan any packet to reveal the hidden truth.")

# Input: Camera or Upload
input_method = st.radio("Select Input Method:", ("Camera", "Upload Image"))

image_data = None
if input_method == "Camera":
    camera_file = st.camera_input("Take a photo of the ingredients")
    if camera_file:
        image_data = camera_file.read()
else:
    uploaded_file = st.file_uploader("Upload an image", type=["jpg", "png"])
    if uploaded_file:
        image_data = uploaded_file.read()

# --- 6. THE ANALYSIS ENGINE ---
if image_data is not None:
    # Display Image
    image = Image.open(st.camera_input("Recapture") if input_method=="Camera" and camera_file else (uploaded_file if uploaded_file else camera_file))
    st.image(image, caption='Scanning...', use_column_width=True)
    
    with st.spinner('AI is analyzing chemical structures...'):
        # Convert image for AI
        image_np = np.array(image)
        
        # AI Reads Text
        result = reader.readtext(image_np, detail=0)
        full_text = " ".join(result).lower()
        
        # Check against Database
        found_flags = []
        for risk, warning in RED_FLAGS.items():
            if risk in full_text:
                found_flags.append(warning)
        
        # --- 7. THE FINAL REPORT (Flashy UI) ---
        st.markdown("---")
        
        if found_flags:
            # DANGER STATE
            st.error(f"❌ DECEPTION DETECTED: {len(found_flags)} Risky Ingredients Found")
            
            # Health Score Calculation
            health_score = max(0, 100 - (len(found_flags) * 20))
            st.progress(health_score / 100, text=f"Health Score: {health_score}/100")
            
            # Display Cards for each risk
            for flag in found_flags:
                st.warning(flag)
                
            st.info("💡 Recommendation: Avoid this product if you are cutting sugar.")
            
        else:
            # SAFE STATE
            st.success("✅ CLEAN LABEL APPROVED")
            st.balloons()
            st.metric(label="Risk Level", value="Low", delta="Safe")
            st.write("No common toxic ingredients detected.")

        # Hide the raw messy text inside an expander (User doesn't see it by default)
        with st.expander("🔍 View Raw AI Analysis Data"):
            st.code(full_text)