import unittest

from utils.follow_up import generate_follow_up_response
from utils.conversation import start_conversation


class FakeResponse:
    def __init__(self, text):
        self.text = text


class FakeModel:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.prompts = []

    def generate_content(self, prompt):
        self.prompts.append(prompt)
        if self.error:
            raise self.error
        return FakeResponse(self.response)


class TestGenerateFollowUpResponse(unittest.TestCase):
    def test_generates_and_stores_one_question(self):
        state = start_conversation("My dog has been vomiting.")
        client = FakeModel("How many times has your dog vomited?")

        result = generate_follow_up_response(
            "Dog", "Labrador", 5, state, model_client=client
        )

        self.assertEqual(result["status"], "question")
        self.assertEqual(
            result["state"]["pending_question"],
            "How many times has your dog vomited?",
        )
        self.assertEqual(len(client.prompts), 1)
        self.assertIn("Labrador", client.prompts[0])

    def test_sufficient_information_completes_conversation(self):
        state = start_conversation("My cat is sneezing.")
        client = FakeModel("SUFFICIENT_INFORMATION")

        result = generate_follow_up_response(
            "Cat", "Persian", 3, state, model_client=client
        )

        self.assertEqual(result["status"], "complete")
        self.assertTrue(result["state"]["is_complete"])
        self.assertEqual(
            result["state"]["completion_reason"], "sufficient_information"
        )

    def test_model_error_completes_without_crashing(self):
        state = start_conversation("My dog is coughing.")
        client = FakeModel(error=RuntimeError("API unavailable"))

        result = generate_follow_up_response(
            "Dog", "Beagle", 4, state, model_client=client
        )

        self.assertEqual(result["status"], "complete")
        self.assertEqual(
            result["state"]["completion_reason"], "question_generation_failed"
        )

    def test_invalid_model_response_completes_safely(self):
        state = start_conversation("My dog is coughing.")
        client = FakeModel("Your dog may have an infection.")

        result = generate_follow_up_response(
            "Dog", "Beagle", 4, state, model_client=client
        )

        self.assertEqual(result["status"], "complete")
        self.assertEqual(
            result["state"]["completion_reason"], "question_generation_failed"
        )

    def test_does_not_call_model_when_question_is_pending(self):
        from utils.conversation import set_pending_question

        state = set_pending_question(
            start_conversation("My dog is coughing."),
            "When did it start?",
        )
        client = FakeModel("Is your dog eating?")

        with self.assertRaises(ValueError):
            generate_follow_up_response(
                "Dog", "Beagle", 4, state, model_client=client
            )

        self.assertEqual(client.prompts, [])


if __name__ == "__main__":
    unittest.main()
