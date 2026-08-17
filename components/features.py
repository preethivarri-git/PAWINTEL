import streamlit as st


def show_features():
    st.markdown(
        """
<h2>Why Choose PawIntel AI?</h2>

<p>
Smart tools to help you better understand your pet's health.
</p>

<div class="features-container">

<div class="feature-item">
<div class="feature-icon">🩺</div>
<h3>Symptom Insights</h3>
<p>
Understand possible health concerns from your pet's
reported symptoms.
</p>
</div>

<div class="feature-item">
<div class="feature-icon">📷</div>
<h3>Visual Analysis</h3>
<p>
Analyze uploaded pet images for visible observations
and potential concerns.
</p>
</div>

<div class="feature-item">
<div class="feature-icon">🧠</div>
<h3>Complete Assessment</h3>
<p>
Combine symptom and image information into one
comprehensive assessment.
</p>
</div>

</div>
""",
        unsafe_allow_html=True
    )