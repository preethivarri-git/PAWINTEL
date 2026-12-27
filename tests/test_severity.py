import unittest

from utils.severity import extract_severity


class TestExtractSeverity(unittest.TestCase):
    def test_extracts_each_supported_level(self):
        for level in ("LOW", "MEDIUM", "HIGH", "CRITICAL"):
            with self.subTest(level=level):
                response = f"## 🚦 Severity Level\n\n{level}\nReason: example."
                self.assertEqual(extract_severity(response), level)

    def test_accepts_risk_level_heading(self):
        response = "## Risk Level\nHIGH\nReason: example."
        self.assertEqual(extract_severity(response), "HIGH")

    def test_is_case_insensitive(self):
        response = "## Severity Level\n\nmedium\nReason: example."
        self.assertEqual(extract_severity(response), "MEDIUM")

    def test_does_not_extract_level_from_unrelated_sections(self):
        response = (
            "## Possible Health Concerns\n"
            "A condition can become HIGH risk in some cases.\n"
            "## What You Can Do Now\n"
            "Monitor the pet."
        )
        self.assertIsNone(extract_severity(response))

    def test_returns_none_for_missing_or_invalid_level(self):
        for response in (
            "",
            None,
            "## Severity Level\n\nUNKNOWN\nReason: unclear.",
            "No severity section is present.",
        ):
            with self.subTest(response=response):
                self.assertIsNone(extract_severity(response))


if __name__ == "__main__":
    unittest.main()
