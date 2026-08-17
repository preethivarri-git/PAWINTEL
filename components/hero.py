import streamlit as st

def hero_section():

    hero_html = """
<div class="hero">
    <h1>🐾 PawIntel AI</h1>
    <h3>Your Intelligent Pet Health Companion</h3>
    <p>
        AI-powered veterinary assistant that helps pet owners understand symptoms.
    </p>
    <button class="hero-button">🚀 Start Assessment</button>
</div>
"""

    st.markdown(hero_html, unsafe_allow_html=True)