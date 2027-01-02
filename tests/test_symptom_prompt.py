import unittest

from prompts.symptom_prompt import build_symptom_prompt


class TestSymptomPrompt(unittest.TestCase):
    def test_existing_call_keeps_six_section_assessment(self):
        prompt = build_symptom_prompt(
            web_research="",
            pet="Dog",
            breed="Labrador",
            age=5,
            symptoms="Mild coughing",
        )

        self.assertIn("## 🩺 Possible Health Concerns", prompt)
        self.assertIn("## 🚦 Severity Level", prompt)
        self.assertIn("## ⚠️ Important Disclaimer", prompt)
        self.assertIn("No verified pet image is available", prompt)
        self.assertNotIn("## 📋 Overall Summary", prompt)

    def test_conversation_summary_adds_overall_summary(self):
        prompt = build_symptom_prompt(
            web_research="",
            pet="Cat",
            breed="Persian",
            age=3,
            symptoms="Scratching its ear",
            conversation_summary=(
                "Initial symptoms: Scratching its ear. "
                "Answer: This has happened for two days."
            ),
        )

        self.assertIn("## 📋 Overall Summary", prompt)
        self.assertIn("This has happened for two days.", prompt)
        self.assertIn("## 🩺 Possible Health Concerns", prompt)

    def test_verified_image_context_is_included(self):
        prompt = build_symptom_prompt(
            web_research="",
            pet="Dog",
            breed="Beagle",
            age=4,
            symptoms="Limping",
            image_context="Verified image. Visible observation: mild swelling near paw.",
        )

        self.assertIn("Verified image", prompt)
        self.assertIn("mild swelling near paw", prompt)
        self.assertNotIn("No verified pet image is available", prompt)

    def test_empty_image_context_uses_symptom_only_instruction(self):
        prompt = build_symptom_prompt(
            web_research="",
            pet="Dog",
            breed="Beagle",
            age=4,
            symptoms="Limping",
            image_context=None,
        )
        normalized_prompt = " ".join(prompt.split())

        self.assertIn("Base the assessment only", normalized_prompt)
        self.assertIn(
            "Do not imply that an image was reviewed",
            normalized_prompt,
        )


if __name__ == "__main__":
    unittest.main()
