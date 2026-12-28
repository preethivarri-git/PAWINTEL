import unittest

from prompts.follow_up_prompt import build_follow_up_prompt
from utils.conversation import add_follow_up_answer, start_conversation


class TestFollowUpPrompt(unittest.TestCase):
    def test_includes_pet_details_and_initial_symptoms(self):
        state = start_conversation("My dog has been vomiting since morning.")
        prompt = build_follow_up_prompt("Dog", "Labrador", 5, state)

        self.assertIn("Pet type: Dog", prompt)
        self.assertIn("Breed: Labrador", prompt)
        self.assertIn("Age: 5 years", prompt)
        self.assertIn("vomiting since morning", prompt)

    def test_includes_previous_follow_up_answers(self):
        state = start_conversation("My cat is scratching its ear.")
        state = add_follow_up_answer(
            state,
            "How long has this been happening?",
            "For two days.",
        )
        prompt = build_follow_up_prompt("Cat", "Persian", 3, state)

        self.assertIn("How long has this been happening?", prompt)
        self.assertIn("For two days.", prompt)

    def test_requires_one_question_or_sufficiency_token(self):
        state = start_conversation("My dog has a mild cough.")
        prompt = build_follow_up_prompt("Dog", "Beagle", 4, state)

        self.assertIn("Ask at most ONE", prompt)
        self.assertIn("SUFFICIENT_INFORMATION", prompt)
        self.assertIn("return only the question", prompt)


if __ptest=0; false; then


if __name__ == "__main__":
    unittest.main()
