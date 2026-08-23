import streamlit as st


def hero_section():

    hero_html = """
<div class="hero">
    <h1>🐾 PawIntel AI</h1>
    <h3>Your Intelligent Pet Health Companion</h3>
    <p>
        AI-powered veterinary assistant that helps pet owners understand symptoms.
    </p>
    <a href="#assessment" class="hero-button">🚀 Start Assessment</a>
</div>
"""

    st.markdown(hero_html, unsafe_allow_html=True)