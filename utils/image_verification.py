from utils.gemini import model


def verify_pet_image(image, pet, model_client=None):
    """Check whether an uploaded image contains the selected pet type.

    The validation wording and strict one-word response match the existing
    Complete Assessment verification behaviour. A model client can be
    injected for isolated tests.
    """
    validation_prompt = f"""
Look carefully at this image.

The selected pet type is: {pet}

Determine whether the image actually contains a {pet}.

Respond with ONLY one word:

VALID

or

INVALID

Do not provide any explanation.
"""

    client = model_client or model
    validation_response = client.generate_content(
        [validation_prompt, image]
    )
    validation_text = getattr(validation_response, "text", None)

    return (
        isinstance(validation_text, str)
        and validation_text.strip().upper() == "VALID"
    )
