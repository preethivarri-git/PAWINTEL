import unittest
from types import SimpleNamespace

from utils.image_verification import verify_pet_image


class FakeModel:
    def __init__(self, response_text):
        self.response_text = response_text
        self.calls = []

    def generate_content(self, content):
        self.calls.append(content)
        return SimpleNamespace(text=self.response_text)


class TestVerifyPetImage(unittest.TestCase):
    def test_valid_response_returns_true(self):
        fake_model = FakeModel("VALID")

        result = verify_pet_image("image-data", "Dog", fake_model)

        self.assertTrue(result)
        self.assertEqual(len(fake_model.calls), 1)
        self.assertIn("selected pet type is: Dog", fake_model.calls[0][0])
        self.assertIs(fake_model.calls[0][1], "image-data")

    def test_lowercase_valid_response_is_accepted(self):
        self.assertTrue(
            verify_pet_image("image-data", "Cat", FakeModel(" valid\n"))
        )

    def test_invalid_response_returns_false(self):
        self.assertFalse(
            verify_pet_image("image-data", "Dog", FakeModel("INVALID"))
        )

    def test_unexpected_or_empty_response_returns_false(self):
        for response in (None, "", "VALID because it looks like a dog"):
            with self.subTest(response=response):
                self.assertFalse(
                    verify_pet_image(
                        "image-data",
                        "Dog",
                        FakeModel(response),
                    )
                )

    def test_model_response_without_text_returns_false(self):
        class EmptyModel:
            def generate_content(self, content):
                return object()

        self.assertFalse(
            verify_pet_image("image-data", "Dog", EmptyModel())
        )


if __name__ == "__main__":
    unittest.main()
