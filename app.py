import streamlit as st
from PIL import Image
# Gemini Model
from utils.gemini import model

# Tavily Web Research
from utils.tavily_search import search_pet_health
from utils.severity import extract_severity
from utils.assessment_validator import validate_assessment
from utils.conversation import (
    answer_pending_question,
    build_symptom_context,
    start_conversation,
)
from utils.follow_up import generate_follow_up_response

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
        width=450
    )

# -----------------------
# BUTTONS
# -----------------------

# Keep the two new symptom-assessment modes together, while preserving
# the existing Image Analysis and Complete Assessment actions.
direct_col, conversation_col = st.columns(2)

with direct_col:
    direct_button = st.button(
        "🔍 Direct Analysis",
        use_container_width=True
    )

with conversation_col:
    conversation_button = st.button(
        "💬 Conversational Analysis",
        use_container_width=True
    )

image_col, full_col = st.columns(2)

with image_col:
    image_button = st.button(
        "📷 Analyze Image",
        use_container_width=True
    )

with full_col:
    full_button = st.button(
        "🧠 Complete Assessment",
        use_container_width=True
    )

# -----------------------
# CONVERSATIONAL ANALYSIS
# -----------------------

if "pawintel_conversation_state" not in st.session_state:
    st.session_state.pawintel_conversation_state = None

if "pawintel_pending_assessment" not in st.session_state:
    st.session_state.pawintel_pending_assessment = None

if direct_button:
    # A direct assessment starts fresh and does not reuse an older conversation.
    st.session_state.pawintel_conversation_state = None
    st.session_state.pawintel_pending_assessment = {
        "symptoms": symptoms,
        "conversation_summary": None,
    }

if conversation_button:
    if not validate_symptoms(symptoms):
        st.warning("Please enter more detailed symptoms before starting.")
    else:
        conversation_state = start_conversation(symptoms)
        st.session_state.pawintel_conversation_state = conversation_state

        if conversation_state["urgent"]:
            st.error(
                "🚨 **Possible emergency warning sign detected.** "
                "Do not wait for more questions or an AI assessment. "
                "Please contact a veterinarian or emergency veterinary clinic "
                "immediately."
            )
        else:
            with st.spinner("Preparing a relevant follow-up question..."):
                follow_up_result = generate_follow_up_response(
                    pet=pet,
                    breed=breed,
                    age=age,
                    conversation_state=conversation_state,
                )

            st.session_state.pawintel_conversation_state = follow_up_result["state"]

            if follow_up_result["status"] == "complete":
                st.session_state.pawintel_pending_assessment = {
                    "symptoms": symptoms,
                    "conversation_summary": build_symptom_context(
                        follow_up_result["state"]
                    ),
                }

if (
    st.session_state.pawintel_conversation_state is not None
    and st.session_state.pawintel_conversation_state.get("pending_question")
):
    current_state = st.session_state.pawintel_conversation_state
    st.markdown("### 💬 A few questions about your pet")
    st.info(current_state["pending_question"])

    with st.form("pawintel_follow_up_form", clear_on_submit=True):
        follow_up_answer = st.text_area(
            "Your answer",
            placeholder="Type your answer here...",
            key="pawintel_follow_up_answer",
        )
        submit_answer = st.form_submit_button("Submit Answer")

    if submit_answer:
        if not follow_up_answer.strip():
            st.warning("Please enter an answer before continuing.")
        else:
            updated_state = answer_pending_question(
                current_state,
                follow_up_answer,
            )
            st.session_state.pawintel_conversation_state = updated_state

            if updated_state["urgent"]:
                st.error(
                    "🚨 **A possible emergency warning sign was reported.** "
                    "Please stop the assessment and contact a veterinarian "
                    "or emergency veterinary clinic immediately."
                )
            elif updated_state["is_complete"]:
                st.session_state.pawintel_pending_assessment = {
                    "symptoms": symptoms,
                    "conversation_summary": build_symptom_context(updated_state),
                }
            else:
                with st.spinner("Considering your answer..."):
                    follow_up_result = generate_follow_up_response(
                        pet=pet,
                        breed=breed,
                        age=age,
                        conversation_state=updated_state,
                    )

                st.session_state.pawintel_conversation_state = follow_up_result["state"]

                if follow_up_result["status"] == "complete":
                    st.session_state.pawintel_pending_assessment = {
                        "symptoms": symptoms,
                        "conversation_summary": build_symptom_context(
                            follow_up_result["state"]
                        ),
                    }

# A completed conversation is assessed once, on this run only.
assessment_request = st.session_state.pawintel_pending_assessment
if assessment_request is not None:
    st.session_state.pawintel_pending_assessment = None


# -----------------------
# SYMPTOM ANALYSIS
# -----------------------

if direct_button or assessment_request is not None:

    assessment_symptoms = (
        assessment_request["symptoms"]
        if assessment_request is not None
        else symptoms
    )
    conversation_summary = (
        assessment_request.get("conversation_summary")
        if assessment_request is not None
        else None
    )
    research_symptoms = assessment_symptoms
    if conversation_summary:
        research_symptoms += "\n\n" + conversation_summary

    if not validate_symptoms(assessment_symptoms):

        st.warning("Please enter more detailed symptoms.")

    else:

        try:

            # Step 1: Search the web for relevant veterinary information
            with st.spinner("🔎 Researching veterinary information..."):

                research_results = search_pet_health(
                    pet=pet,
                    breed=breed,
                    symptoms=research_symptoms
                )

            # Step 2: Convert search results into research context
            web_research = ""

            for result in research_results:

                title = result.get("title", "")
                url = result.get("url", "")
                content = result.get("content", "")

                web_research += f"""
Source: {title}
URL: {url}
Information:
{content}

-------------------------
"""

            # Step 3: Verify an optional image and collect cautious visual context.
            image_context = None
            if uploaded_file is not None:
                with st.spinner("🔎 Verifying uploaded image..."):
                    uploaded_file.seek(0)
                    image = Image.open(uploaded_file)
                    from utils.image_verification import verify_pet_image

                    image_is_valid = verify_pet_image(image, pet)

                if image_is_valid:
                    visual_prompt = """
Describe only visible, relevant observations in this pet image.
Do not diagnose a disease or infer symptoms that cannot be seen.
Mention uncertainty and image limitations.
"""
                    with st.spinner("📷 Reviewing visible image observations..."):
                        visual_response = model.generate_content(
                            [visual_prompt, image]
                        )
                    visual_text = getattr(visual_response, "text", None)
                    if isinstance(visual_text, str) and visual_text.strip():
                        image_context = (
                            "The uploaded image was verified as containing "
                            f"the selected {pet}.\nVisible observations:\n"
                            f"{visual_text.strip()}"
                        )
                    else:
                        st.warning(
                            "The image contains the selected pet, but no "
                            "readable visual observations were returned. "
                            "The assessment will use symptoms only."
                        )
                else:
                    st.warning(
                        f"🚫 The uploaded image does not appear to show a {pet}. "
                        "It will be ignored; the assessment will continue "
                        "using the reported symptoms."
                    )

            # Step 4: Build the Gemini prompt.
            prompt = build_symptom_prompt(
                web_research=web_research,
                pet=pet,
                breed=breed,
                age=age,
                symptoms=assessment_symptoms,
                conversation_summary=conversation_summary,
                image_context=image_context,
            )

            # Step 5: Generate the assessment
            with st.spinner("🧠 Analyzing symptoms..."):

                response = model.generate_content(prompt)

                st.subheader("🔍 Symptom Analysis")

            response_text = getattr(response, "text", None)
            assessment_check = validate_assessment(response_text)

            if not assessment_check["is_valid"]:
                incomplete_sections = (
                    assessment_check["missing_sections"]
                    + assessment_check["empty_sections"]
                )

                if incomplete_sections:
                    section_list = ", ".join(incomplete_sections)
                    st.warning(
                        "The AI assessment may be incomplete. "
                        f"Please review these sections: {section_list}. "
                        "This check only verifies response structure, not "
                        "medical accuracy or safety."
                    )
                else:
                    st.warning(
                        "The AI did not return a readable text assessment. "
                        "Please try again or consult a veterinarian."
                    )

            # -----------------------
            # SEVERITY CARD & URGENCY GUIDANCE
            # -----------------------

            severity = extract_severity(response_text)

            severity_info = {
                "LOW": {
                    "icon": "🟢",
                    "title": "Low Severity",
                    "message": (
                        "The reported symptoms appear relatively mild. "
                        "Continue monitoring your pet and watch for changes."
                    )
                },
                "MEDIUM": {
                    "icon": "🟡",
                    "title": "Moderate Severity",
                    "message": (
                        "The symptoms may require veterinary attention "
                        "if they persist, worsen, or are accompanied by "
                        "additional warning signs."
                    )
                },
                "HIGH": {
                    "icon": "🟠",
                    "title": "High Severity",
                    "message": (
                        "The symptoms may indicate a potentially serious "
                        "problem. Veterinary attention should be sought promptly."
                    )
                },
                "CRITICAL": {
                    "icon": "🔴",
                    "title": "Critical / Emergency",
                    "message": (
                        "The reported symptoms may indicate a possible "
                        "emergency. Seek immediate veterinary attention."
                    )
                }
            }

            if severity is None:
                st.warning(
                    "PawIntel could not reliably identify a severity level "
                    "from the AI response. Please review the assessment below "
                    "and contact a veterinarian if you are concerned. "
                    "Do not interpret the missing severity level as LOW risk."
                )
            else:
                info = severity_info[severity]

                st.markdown(
                    f"""<div class="severity-card severity-{severity.lower()}">
<div class="severity-header">
<span class="severity-icon">{info["icon"]}</span>
<div>
<div class="severity-label">SEVERITY LEVEL</div>
<div class="severity-title">{info["title"]}</div>
</div>
</div>
<p class="severity-message">{info["message"]}</p>
</div>""",
                    unsafe_allow_html=True
                )

                if severity == "CRITICAL":
                    st.error(
                        "🚨 **EMERGENCY GUIDANCE**\n\n"
                        "Your pet's reported symptoms may require immediate veterinary attention. "
                        "Please contact a veterinarian or emergency veterinary clinic as soon as possible."
                    )
                elif severity == "HIGH":
                    st.warning(
                        "⚠️ **URGENT VETERINARY ATTENTION**\n\n"
                        "Your pet's symptoms may indicate a serious problem. "
                        "Please seek veterinary attention promptly, especially if the symptoms worsen "
                        "or your pet's condition changes."
                    )
                elif severity == "MEDIUM":
                    st.info(
                        "🩺 **VETERINARY GUIDANCE**\n\n"
                        "Consider consulting a veterinarian if the symptoms persist, worsen, "
                        "or new concerning symptoms appear."
                    )
                elif severity == "LOW":
                    st.success(
                        "🐾 **MONITORING GUIDANCE**\n\n"
                        "The reported symptoms appear relatively mild. Continue monitoring your pet "
                        "and seek veterinary advice if the condition changes or worsens."
                    )

            # -----------------------
            # AI ASSESSMENT
            # -----------------------

            if isinstance(response_text, str) and response_text.strip():
                st.markdown(response_text)
            else:
                st.warning(
                    "No readable assessment text was returned by the AI. "
                    "Please try again or consult a veterinarian."
                )

            st.info(
                "💡 This assessment is based on the symptoms and any follow-up answers you provided "
                "and information retrieved from veterinary sources. "
                "It is intended for educational guidance only."
            )

            # -----------------------
            # RESEARCH SOURCES
            # -----------------------

            st.markdown("---")
            st.subheader("📚 Research Sources")

            source_count = 0

            for result in research_results:

                title = result.get("title", "").strip()
                url = result.get("url", "").strip()

                if url and source_count < 2:

                    if title:
                        st.markdown(f"**{title}**")

                    st.markdown(
                        f"**🔗 [{url}]({url})**"
                    )

                    source_count += 1

        except Exception as e:

            st.error("Symptom analysis failed.")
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

            # -----------------------
            # VERIFY IMAGE
            # -----------------------

            validation_prompt = f"""
Look carefully at this image.

The selected pet type is: {pet}

Determine whether the image actually contains a {pet}.

Respond with ONLY one word:

VALID

or

INVALID

Do not provide any explanation.
"""

            with st.spinner("🔎 Verifying uploaded image..."):

                validation_response = model.generate_content(
                    [validation_prompt, image]
                )

            validation_result = validation_response.text.strip().upper()

            image_is_valid = validation_result == "VALID"

            # -----------------------
            # INVALID IMAGE
            # -----------------------

            if not image_is_valid:

                st.warning(
                    f"🚫 The uploaded image does not appear to show a {pet}. "
                    "The image will not be used for this assessment."
                )

                full_prompt = f"""
Pet Information:

Type: {pet}
Breed: {breed}
Age: {age} years

Reported Symptoms:

{symptoms}

IMPORTANT IMAGE LIMITATION:

The uploaded image was determined not to contain the selected pet.

DO NOT use the uploaded image or any visual information from it.

The assessment must be based SOLELY on:

• Pet type
• Breed
• Age
• Reported symptoms

At the beginning of your response, clearly state:

📋 **Assessment Basis**

This assessment is based solely on the pet's information and
reported symptoms. The uploaded image was not used because it
did not appear to show the selected pet.

Then provide:

# Possible Conditions

List possible health conditions or concerns associated with the
reported symptoms.

Do not claim that any condition is confirmed.

# Risk Level

Choose ONLY one:

LOW
MEDIUM
HIGH
CRITICAL

Explain why this risk level was selected.

# Possible Causes

Explain possible causes or contributing factors.

# Recommendations

Provide safe, general recommendations.

If there is a potentially life-threatening situation, clearly use:

🚨 **EMERGENCY**

If prompt veterinary attention is needed, clearly use:

⚠️ **VETERINARY ATTENTION NEEDED**

# Disclaimer

**⚠️ DISCLAIMER**

This assessment is for educational guidance only and is not a
veterinary diagnosis or substitute for professional veterinary care.

Do not claim certainty.
Do not use or refer to visual information from the uploaded image.
"""

                with st.spinner(
                    "🧠 Generating symptom-based assessment..."
                ):

                    response = model.generate_content(full_prompt)

            # -----------------------
            # VALID PET IMAGE
            # -----------------------

            else:

                full_prompt = f"""
Pet Information:

Type: {pet}
Breed: {breed}
Age: {age} years

Reported Symptoms:

{symptoms}

The uploaded image has been verified as containing the selected pet.

Analyze BOTH:

1. The reported symptoms and pet information
2. Visual observations from the uploaded pet image

At the beginning of your response, clearly state:

📋 **Assessment Basis**

This assessment uses the pet's information, reported symptoms,
and visual observations from the uploaded pet image.

Then provide:

# Possible Conditions

List possible health conditions or concerns.

Do not claim that any condition is confirmed.

# Image Findings

Describe only relevant visible observations from the pet image.

# Risk Level

Choose ONLY one:

LOW
MEDIUM
HIGH
CRITICAL

Explain why this risk level was selected.

# Possible Causes

Explain possible causes or contributing factors.

# Recommendations

Provide safe, general recommendations.

If there is a potentially life-threatening situation, clearly use:

🚨 **EMERGENCY**

If prompt veterinary attention is needed, clearly use:

⚠️ **VETERINARY ATTENTION NEEDED**

# Disclaimer

**⚠️ DISCLAIMER**

This assessment is for educational guidance only and is not a
veterinary diagnosis or substitute for professional veterinary care.

Do not claim certainty.
Do not replace veterinary advice.
"""

                with st.spinner(
                    "🧠 Generating complete assessment..."
                ):

                    response = model.generate_content(
                        [full_prompt, image]
                    )

            st.subheader("🧠 Complete Pet Health Assessment")

            st.markdown(response.text)

        except Exception as e:

            st.error("Assessment failed.")

            st.write(str(e))