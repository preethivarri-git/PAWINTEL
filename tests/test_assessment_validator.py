import unittest

from utils.assessment_validator import REQUIRED_SECTIONS, validate_assessment


def complete_assessment():
    return "\n\n".join(
        f"## {section}\n\nExample content for {section}."
        for section in REQUIRED_SECTIONS
    )


class TestValidateAssessment(unittest.TestCase):
    def test_accepts_all_required_non_empty_sections(self):
        result = validate_assessment(complete_assessment())

        self.assertTrue(result["is_valid"])
        self.assertEqual(result["missing_sections"], [])
        self.assertEqual(result["empty_sections"], [])
        self.assertIsNone(result["error"])

    def test_reports_missing_sections(self):
        response = complete_assessment().replace(
            "## Important Disclaimer\n\nExample content for Important Disclaimer.",
            "",
        )

        result = validate_assessment(response)

        self.assertFalse(result["is_valid"])
        self.assertEqual(result["missing_sections"], ["Important Disclaimer"])

    def test_reports_empty_sections(self):
        response = complete_assessment().replace(
            "## What You Can Do Now\n\nExample content for What You Can Do Now.",
            "## What You Can Do Now\n\n",
        )

        result = validate_assessment(response)

        self.assertFalse(result["is_valid"])
        self.assertEqual(result["empty_sections"], ["What You Can Do Now"])

    def test_accepts_different_heading_levels_and_emoji(self):
        response = complete_assessment().replace(
            "## Severity Level", "### 🚦 Severity Level"
        ).replace(
            "## Important Disclaimer", "#### ⚠️ Important Disclaimer"
        )

        result = validate_assessment(response)

        self.assertTrue(result["is_valid"])

    def test_does_not_accept_heading_text_without_markdown_heading(self):
        response = complete_assessment().replace(
            "## Important Disclaimer", "Important Disclaimer"
        )

        result = validate_assessment(response)

        self.assertFalse(result["is_valid"])
        self.assertEqual(result["missing_sections"], ["Important Disclaimer"])

    def test_handles_empty_and_non_string_responses(self):
        for response in ("", "   ", None, 123):
            with self.subTest(response=response):
                result = validate_assessment(response)

                self.assertFalse(result["is_valid"])
                self.assertEqual(result["missing_sections"], list(REQUIRED_SECTIONS))
                self.assertIsNotNone(result["error"])

    def test_does_not_count_content_from_next_section(self):
        response = (
            "## Possible Health Concerns\n"
            "## Severity Level\n"
            "MEDIUM\n"
            "## Why This May Be Happening\n"
            "Some explanation.\n"
            "## What You Can Do Now\n"
            "Some safe steps.\n"
            "## When to See a Veterinarian\n"
            "Seek help if symptoms worsen.\n"
            "## Important Disclaimer\n"
            "Educational guidance only."
        )

        result = validate_assessment(response)

        self.assertFalse(result["is_valid"])
        self.assertIn("Possible Health Concerns", result["empty_sections"])

    def test_duplicate_heading_does_not_make_missing_section_valid(self):
        response = complete_assessment() + "\n\n## Severity Level\n\nMore text."

        result = validate_assessment(response)

        self.assertTrue(result["is_valid"])

