def build_complete_prompt(
    vet_knowledge,
    pet,
    breed,
    age,
    symptoms
):
    return f"""
Veterinary Knowledge

{vet_knowledge}

Pet Information

Pet Type:
{pet}

Breed:
{breed}

Age:
{age} years

Symptoms

{symptoms}

First verify that the uploaded image belongs to a {pet}.

If not,

reply that the wrong animal image has been uploaded.

Otherwise continue.

Generate

## Possible Conditions

## Image Findings

## Severity Level
Choose ONLY one:
LOW
MEDIUM
HIGH
CRITICAL

## Recommendations

## Preventive Care

## Disclaimer

Do not provide a definite diagnosis.

Always encourage visiting a licensed veterinarian.
"""