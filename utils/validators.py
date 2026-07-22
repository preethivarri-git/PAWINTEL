from data.dog_breeds import DOG_BREEDS
from data.cat_breeds import CAT_BREEDS


def get_breed_list(pet):
    """
    Returns the correct breed list
    based on selected pet.
    """

    if pet == "Dog":
        return DOG_BREEDS

    return CAT_BREEDS


def get_max_age(pet):
    """
    Maximum realistic age.
    """

    if pet == "Dog":
        return 25

    return 30


def validate_symptoms(symptoms):
    """
    Basic symptom validation.
    """

    symptoms = symptoms.strip()

    if len(symptoms) < 5:
        return False

    return True


def validate_uploaded_image(selected_pet, response_text):
    """
    Checks whether Gemini detected
    the wrong animal.

    Returns False if Gemini says
    the uploaded image is not
    the selected pet.
    """

    text = response_text.lower()

    if selected_pet == "Dog":

        if "not appear to be a dog" in text:
            return False

    if selected_pet == "Cat":

        if "not appear to be a cat" in text:
            return False

    return True