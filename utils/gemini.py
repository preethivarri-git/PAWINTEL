import streamlit as st
import google.generativeai as genai

MODEL_NAME = "gemini-2.5-flash"

genai.configure(
    api_key=st.secrets["GEMINI_API_KEY"]
)

model = genai.GenerativeModel(MODEL_NAME)