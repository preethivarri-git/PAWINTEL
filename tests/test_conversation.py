import unittest

from utils.conversation import (
    MAX_FOLLOW_UP_QUESTIONS,
    add_follow_up_answer,
    build_symptom_context,
    can_ask_follow_up,
    complete_conversation,
    has_urgent_warning_signs,
    start_conversation,
)


class TestUrgentWarningSigns(unittest.TestCase):
    def test_detects_clear_urgent_phrases(self):
        examples = (
            "My dog is struggling to breathe.",
            "My cat had a seizure.",
            "My pet collapsed and is unresponsive.",
            "My dog ate poison.",
            "My cat was hit by a car.",
            "My pet has severe bleeding.",
        )
        for symptoms in examples:
            with self.subTest(symptoms=symptoms):
                self.assertTrue(has_urgent_warning_signs(symptoms))

    def test_does_not_flag_empty_or_unrelated_text(self):
        self.assertFalse(has_urgent_warning_signs(""))
        self.assertFalse(has_urgent_warning_signs(None))
        self.assertFalse(has_urgent_warning_signs("My dog has been scratching."))

    def test_ignores_simple_negated_urgent_phrase(self):
        self.assertFalse(
            has_urgent_warning_signs("My dog has no difficulty breathing.")
        )


class TestConversationState(unittest.TestCase):
    def test_starts_with_clean_state(self):
        state = start_conversation("My dog has been vomiting since morning.")

        self.assertEqual(state["initial_symptoms"], "My dog has been vomiting since morning.")
        self.assertEqual(state["questions"], [])
        self.assertFalse(state["is_complete"])
        self.assertFalse(state["urgent"])
        self.assertTrue(can_ask_follow_up(state))

    def test_urgent_initial_symptoms_stop_follow_up(self):
        state = start_conversation("My cat is struggling to breathe.")

        self.assertTrue(state["urgent"])
        self.assertTrue(state["is_complete"])
        self.assertEqual(state["completion_reason"], "urgent_warning_sign")
        self.assertFalse(can_ask_follow_up(state))

    def test_answers_are_recorded_without_mutating_original_state(self):
        original = start_conversation("My dog is vomiting.")
        updated = add_follow_up_answer(
            original,
            "When did it start?",
            "About two hours ago.",
        )

        self.assertEqual(len(original["questions"]), 0)
        self.assertEqual(len(updated["questions"]), 1)
        self.assertEqual(updated["questions"][0]["answer"], "About two hours ago.")
        self.assertTrue(can_ask_follow_up(updated))

    def test_four_question_limit_completes_conversation(self):
        state = start_conversation("My dog is limping.")
        for index in range(MAX_FOLLOW_UP_QUESTIONS):
            state = add_follow_up_answer(
                state,
                f"Question {index + 1}?",
                f"Answer {index + 1}.",
            )

        self.assertEqual(len(state["questions"]), 4)
        self.assertTrue(state["is_complete"])
        self.assertEqual(state["completion_reason"], "question_limit_reached")
        self.assertFalse(can_ask_follow_up(state))

    def test_urgent_answer_stops_conversation_immediately(self):
        state = start_conversation("My dog seems unwell.")
        state = add_follow_up_answer(
            state,
            "How is your dog breathing?",
            "He is struggling to breathe.",
        )

        self.assertTrue(state["urgent"])
        self.assertTrue(state["is_complete"])
        self.assertEqual(state["completion_reason"], "urgent_warning_sign")
        self.assertFalse(can_ask_follow_up(state))

    def test_duplicate_questions_are_rejected(self):
        state = start_conversation("My cat is not eating.")
        state = add_follow_up_answer(state, "When did it start?", "Yesterday.")

        with self.assertRaises(ValueError):
            add_follow_up_answer(state, "  WHEN DID IT START? ", "This morning.")

    def test_empty_answers_and_questions_are_rejected(self):
        state = start_conversation("My cat is sneezing.")
        with self.assertRaises(ValueError):
            add_follow_up_answer(state, "", "Yesterday.")
        with self.assertRaises(ValueError):
            add_follow_up_answer(state, "When did it start?", "  ")

    def test_can_finish_early_when_enough_information_is_available(self):
        state = start_conversation("My dog has a mild cough.")
        state = add_follow_up_answer(state, "When did it start?", "This morning.")
        completed = complete_conversation(state)

        self.assertTrue(completed["is_complete"])
        self.assertEqual(completed["completion_reason"], "sufficient_information")
        self.assertTrue(can_ask_follow_up(state))
        self.assertFalse(can_ask_follow_up(completed))

    def test_builds_prompt_context_from_all_answers(self):
        state = start_conversation("My cat is scratching its ear.")
        state = add_follow_up_answer(
            state,
            "How long has this been happening?",
            "For two days.",
        )
        context = build_symptom_context(state)

        self.assertIn("My cat is scratching its ear.", context)
        self.assertIn("How long has this been happening?", context)
        self.assertIn("For two days.", context)


if __name__ == "__main__":
    unittest.main()
