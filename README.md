# 🐾 PawIntel AI

### AI-Powered Pet Health Copilot for Dogs & Cats

PawIntel AI is an AI/ML-powered pet health assistant designed to provide preliminary, educational health guidance for dogs and cats.

Users can enter their pet's information and symptoms, upload a pet image, and receive an AI-generated assessment supported by web research from veterinary sources.

> ⚠️ **Disclaimer:** PawIntel AI provides educational guidance only. It is not a substitute for professional veterinary diagnosis, treatment, or medical advice. Always consult a licensed veterinarian for your pet's health concerns.

---

## 🌟 Features

### 🩺 Symptom Analysis
- Analyze reported symptoms using AI.
- Uses real-time web research to retrieve relevant veterinary information.
- Generates structured health concerns, possible causes, recommendations, and veterinary guidance.
- Provides a dynamic severity level.

### 📷 Image Analysis
- Upload a pet image for AI-based visual analysis.
- Identifies visible observations and possible concerns.
- Designed to provide visual guidance rather than a definitive diagnosis.

### 🧠 Complete Assessment
- Combines pet information, reported symptoms, and image analysis.
- Provides a more comprehensive AI-generated assessment.

### 🐶 Breed Validation
- Pet type and breed are validated using predefined dog and cat breed data.
- Age input is restricted according to realistic pet lifespan limits.

### 🔍 Smart Image Verification
- Verifies whether the uploaded image matches the selected pet type.
- Prevents an unrelated animal image from being incorrectly used for assessment.

### 🚦 Severity / Urgency Guidance
- Classifies symptom severity into:
  - 🟢 Low
  - 🟡 Medium
  - 🟠 High
  - 🔴 Critical / Emergency
- Displays a visual severity indicator to make urgency easier to understand.

### 📚 Veterinary Web Research
- Uses Tavily to retrieve relevant online veterinary information.
- Displays research sources and clickable URLs.
- Prioritizes veterinary hospitals, universities, veterinary schools, animal health organizations, and veterinary professionals.

---

## 🛠️ Tech Stack

- **Python**
- **Streamlit**
- **Google Gemini**
- **Tavily AI Search**
- **Pillow**
- **python-dotenv**
- HTML/CSS for UI customization

---

## 🏗️ Project Architecture

```text
PAWINTEL/
│
├── assets/
│   └── style.css
│
├── components/
│   ├── features.py
│   ├── footer.py
│   ├── hero.py
│   ├── pet_form.py
│   ├── result_cards.py
│   └── sidebar.py
│
├── prompts/
│   ├── symptom_prompt.py
│   ├── image_prompt.py
│   └── complete_prompt.py
│
├── utils/
│   ├── gemini.py
│   ├── tavily_search.py
│   └── validators.py
│
├── app.py
├── requirements.txt
├── test_tavily.py
├── .gitignore
└── README.md