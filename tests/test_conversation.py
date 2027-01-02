import unittest

from utils.conversation import (
    MAX_FOLLOW_UP_QUESTIONS,
    add_follow_up_answer,
    answer_pending_question,
    build_symptom_context,
    can_ask_follow_up,
    complete_conversation,
    has_urgent_warning_signs,
    process_follow_up_response,
    set_pending_question,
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

    def test_detects_additional_common_owner_wording(self):
        examples = (
            "My dog is gasping for air.",
            "My cat is choking.",
            "My dog has blue gums.",
            "My cat cannot pee.",
            "My pet is bleeding heavily.",
            "My dog was run over.",
            "My cat has heat stroke.",
        )
        for symptoms in examples:
            with self.subTest(symptoms=symptoms):
                self.assertTrue(has_urgent_warning_signs(symptoms))

    def test_does_not_flag_empty_or_unrelated_text(self):
        self.assertFalse(has_urgent_warning_signs(""))
        self.assertFalse(has_urgent_warning_signs(None))
        self.assertFalse(has_urgent_warning_signs("My dog has been scratching."))

    def test_ignores_clear_simple_negation(self):
        examples = (
            "My dog has no difficulty breathing.",
            "My cat is not struggling to breathe.",
            "My dog does not have trouble breathing.",
            "My cat is without signs of choking.",
            "My dog is no longer struggling to breathe.",
        )
        for symptoms in examples:
            with self.subTest(symptoms=symptoms):
                self.assertFalse(has_urgent_warning_signs(symptoms))

    def test_uncertainty_does_not_suppress_possible_warning_sign(self):
        examples = (
            "I am not sure if my dog is struggling to breathe.",
            "My cat might be having a seizure.",
            "I think my dog may be choking.",
        )
        for symptoms in examples:
            with self.subTest(symptoms=symptoms):
                self.assertTrue(has_urgent_warning_signs(symptoms))

    def test_contradictory_later_clause_keeps_urgent_warning(self):
        examples = (
            "No breathing difficulty, but now struggling to breathe.",
            "My dog was not choking earlier; now he is choking.",
            "No signs of a seizure, however my cat is having a seizure.",
        )
        for symptoms in examples:
            with self.subTest(symptoms=symptoms):
                self.assertTrue(has_urgent_warning_signs(symptoms))

    def test_explicit_denial_in_one_clause_does_not_hide_other_warning(self):
        self.assertTrue(
            has_urgent_warning_signs(
                "My dog has no trouble breathing, but has blue gums."
            )
        )

    def test_negation_in_a_separate_clause_does_not_trigger(self):
        self.assertFalse(
            has_urgent_warning_signs(
                "My dog has no trouble breathing, and is eating normally."
            )
        )


class TestConversationState(unittest.TestCase):
    def test_starts_with_clean_state(self):
        state = start_conversation("My dog has been vomiting since morning.")

        self.assertEqual(state["initial_symptoms"], "My dog has been vomiting since morning.")
        self.assertEqual(state["questions"], [])
        self.assertIsNone(state["pending_question"])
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

    def test_pending_question_blocks_another_question_until_answered(self):
        state = start_conversation("My dog has been vomiting.")
        pending = set_pending_question(state, "How many times has your dog vomited?")

        self.assertEqual(pending["pending_question"], "How many times has your dog vomited?")
        self.assertTrue(can_ask_follow_up(state))
        self.assertFalse(can_ask_follow_up(pending))

    def test_answer_pending_question_records_matching_question_and_clears_it(self):
        state = start_conversation("My dog has been vomiting.")
        pending = set_pending_question(state, "How many times has your dog vomited?")
        answered = answer_pending_question(pending, "Twice today.")

        self.assertEqual(len(answered["questions"]), 1)
        self.assertEqual(answered["questions"][0]["question"], "How many times has your dog vomited?")
        self.assertEqual(answered["questions"][0]["answer"], "Twice today.")
        self.assertIsNone(answered["pending_question"])
        self.assertTrue(can_ask_follow_up(answered))
        self.assertEqual(pending["questions"], [])

    def test_pending_question_rejects_empty_or_duplicate_question(self):
        state = start_conversation("My cat is scratching its ear.")
        with self.assertRaises(ValueError):
            set_pending_question(state, " ")
        pending = set_pending_question(state, "How long has this been happening?")
        with self.assertRaises(ValueError):
            set_pending_question(pending, "Is your cat scratching its ear?")

    def test_pending_question_rejects_answer_for_different_question(self):
        state = start_conversation("My dog is limping.")
        pending = set_pending_question(state, "When did the limping start?")
        with self.assertRaises(ValueError):
            add_follow_up_answer(pending, "Is your dog eating?", "Yes.")

    def test_cannot_answer_when_no_question_is_pending(self):
        state = start_conversation("My cat is sneezing.")
        with self.assertRaises(ValueError):
            answer_pending_question(state, "Yesterday.")

    def test_completion_clears_pending_question(self):
        state = start_conversation("My dog has a mild cough.")
        pending = set_pending_question(state, "When did it start?")
        completed = complete_conversation(pending)

        self.assertTrue(completed["is_complete"])
        self.assertIsNone(completed["pending_question"])
        self.assertEqual(pending["pending_question"], "When did it start?")

    def test_valid_ai_question_becomes_pending(self):
        state = start_conversation("My dog has been vomiting.")
        result = process_follow_up_response(state, "How many times has your dog vomited?")

        self.assertEqual(result["status"], "question")
        self.assertEqual(result["state"]["pending_question"], "How many times has your dog vomited?")

    def test_sufficient_information_completes_conversation(self):
        state = start_conversation("My cat is sneezing.")
        result = process_follow_up_response(state, "SUFFICIENT_INFORMATION")

        self.assertEqual(result["status"], "complete")
        self.assertTrue(result["state"]["is_complete"])
        self.assertEqual(result["state"]["completion_reason"], "sufficient_information")

    def test_empty_or_malformed_ai_response_completes_safely(self):
        for response in ("", None, "Maybe your pet has an infection.", "Is your pet eating? Is it drinking?"):
            with self.subTest(response=response):
                state = start_conversation("My dog is coughing.")
                result = process_follow_up_response(state, response)
                self.assertEqual(result["status"], "complete")
                self.assertEqual(result["state"]["completion_reason"], "question_generation_failed")

    def test_duplicate_ai_question_completes_instead_of_repeating(self):
        state = start_conversation("My dog is limping.")
        state = add_follow_up_answer(state, "When did it start?", "This morning.")
        result = process_follow_up_response(state, "When did it start?")

        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["state"]["completion_reason"], "question_generation_failed")

    def test_multiline_or_numbered_ai_output_is_rejected(self):
        for response in ("When did it start?\nPlease answer.", "1. When did it start?"):
            with self.subTest(response=response):
                state = start_conversation("My cat is scratching.")
                result = process_follow_up_response(state, response)
                self.assertEqual(result["status"], "complete")
                self.assertEqual(result["state"]["completion_reason"], "question_generation_failed")


if __name__ == "__main__":
    unittest.main()
