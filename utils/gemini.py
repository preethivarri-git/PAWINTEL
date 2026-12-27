import os

import streamlit as st
import google.generativeai as genai


MODEL_NAME = "gemini-2.5-flash"


def _get_api_key():
    """Read the Gemini key when the model is first requested."""
    api_key = None

    try:
        api_key = st.secrets.get("GEMINI_API_KEY")
    except Exception:
        # Streamlit secrets may be unavailable during local setup or testing.
        pass

    return api_key or os.getenv("GEMINI_API_KEY")


class LazyGeminiModel:
    """Create the Gemini model only when an assessment actually needs it."""

    def __init__(self):
        self._model = None

    def _get_model(self):
        if self._model is None:
            api_key = _get_api_key()

            if not api_key:
                raise RuntimeError(
                    "Gemini API key not found. Add GEMINI_API_KEY to "
                    ".streamlit/secrets.toml or your environment variables."
                )

            genai.configure(api_key=api_key)
            self._model = genai.GenerativeModel(MODEL_NAME)

        return self._model

    def generate_content(self, *args, **kwargs):
        """Preserve the existing model.generate_content(...) interface."""
        return self._get_model().generate_content(*args, **kwargs)


# Keep the existing import style in app.py:
# from utils.gemini import model
model = LazyGeminiModel()
