import streamlit as st
from PIL import Image
st.set_page_config(
    page_title="PawIntel AI",
    page_icon="🐾",
    layout="wide"
)
def load_css():
    with open("assets/style.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()
# Gemini Model
from utils.gemini import model

# Validators
from utils.validators import (
    get_breed_list,
    get_max_age,
    validate_symptoms,
    validate_uploaded_image
)

# Prompt Builders
from prompts.symptom_prompt import build_symptom_prompt
from prompts.image_prompt import build_image_prompt
from prompts.complete_prompt import build_complete_prompt
from components.hero import hero_section
from components.features import show_features
hero_section()
show_features()
# -----------------------
# SIDEBAR
# -----------------------
with st.sidebar:

    st.divider()

    st.markdown("""
### Features

✅ Symptom Analysis

✅ Image Analysis

✅ Complete Assessment

✅ Breed Validation

✅ Smart Image Verification

### Disclaimer

This application provides educational guidance only.

Always consult a licensed veterinarian.
""")

# -----------------------
# MAIN PAGE
# -----------------------

st.title("🐾 AI Pet Health Copilot")

st.caption(
    "Early AI-assisted health assessment for Dogs and Cats."
)
# -----------------------
# LOAD KNOWLEDGE BASE
# -----------------------

with open("data/vet_guide.txt", "r", encoding="utf-8") as f:
    vet_knowledge = f.read()

# -----------------------
# INPUTS
# -----------------------

st.subheader("🐶 Pet Information")

col1, col2 = st.columns(2)

with col1:
    st.markdown('<div id="assessment"></div>', unsafe_allow_html=True)
    pet = st.selectbox(
        "Pet Type",
        ["Dog", "Cat"]
    )

    breed = st.selectbox(
        "Breed",
        get_breed_list(pet)
    )

with col2:

    age = st.number_input(
        "Age (Years)",
        min_value=0,
        max_value=get_max_age(pet),
        value=1,
        step=1
    )

    uploaded_file = st.file_uploader(
        "Upload Pet Image",
        type=["jpg", "jpeg", "png"]
    )

symptoms = st.text_area(
    "Symptoms",
    height=150
)

# -----------------------
# IMAGE PREVIEW
# -----------------------

if uploaded_file:

    st.image(
        uploaded_file,
        caption="Uploaded Image",
        use_container_width=True
    )

# -----------------------
# BUTTONS
# -----------------------

colA, colB, colC = st.columns(3)

with colA:
    symptom_button = st.button("🔍 Analyze Symptoms")

with colB:
    image_button = st.button("📷 Analyze Image")

with colC:
    full_button = st.button("🧠 Complete Assessment")

# -----------------------
# SYMPTOM ANALYSIS
# -----------------------

if symptom_button:

    if not symptoms.strip():

        st.warning("Please enter symptoms.")

    else:

        prompt = f"""
Veterinary Knowledge:

{vet_knowledge}

Pet Type: {pet}
Breed: {breed}
Age: {age}

Symptoms:
{symptoms}

Provide:

# Possible Conditions

# Risk Level
(LOW/MEDIUM/HIGH/CRITICAL)

# Advice

# Disclaimer

Do not claim certainty.
"""

        try:

            with st.spinner("Analyzing symptoms..."):
                response = model.generate_content(prompt)

            st.subheader("🔍 Symptom Analysis")
            st.markdown(response.text)

        except Exception as e:

            st.error("Analysis failed.")
            st.write(str(e))

# -----------------------
# IMAGE ANALYSIS
# -----------------------

if image_button:

    if uploaded_file is None:

        st.warning("Please upload an image first.")

    else:

        try:

            image = Image.open(uploaded_file)

            vision_prompt = """
Analyze this pet image.

Provide:

# Visible Observations

# Possible Concerns

# Recommended Action

Do not diagnose disease.
Do not claim certainty.
Mention limitations.
"""

            with st.spinner("Analyzing image..."):

                response = model.generate_content(
                    [vision_prompt, image]
                )

            st.subheader("📷 Image Analysis")
            st.markdown(response.text)

        except Exception as e:

            st.error("Image analysis failed.")
            st.write(str(e))

# -----------------------
# COMPLETE ASSESSMENT
# -----------------------

if full_button:

    if not symptoms.strip():

        st.warning("Please enter symptoms.")

    elif uploaded_file is None:

        st.warning("Please upload a pet image.")

    else:

        try:

            image = Image.open(uploaded_file)

            full_prompt = f"""
Veterinary Knowledge:

{vet_knowledge}

Pet Information:

Type: {pet}
Breed: {breed}
Age: {age}

Symptoms:
{symptoms}

Analyze BOTH symptoms and image.

Provide:

# Possible Conditions

# Image Findings

# Risk Level
(LOW/MEDIUM/HIGH/CRITICAL)

# Recommendations

# Disclaimer

Do not claim certainty.
Do not replace veterinary advice.
"""

            with st.spinner("Generating complete assessment..."):

                response = model.generate_content(
                    [full_prompt, image]
                )

            st.subheader("🧠 Complete Pet Health Assessment")
            st.markdown(response.text)

        except Exception as e:

            st.error("Assessment failed.")
            st.write(str(e))