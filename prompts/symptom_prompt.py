def build_symptom_prompt(
    vet_knowledge,
    pet,
    breed,
    age,
    symptoms
):
    return f"""
Veterinary Knowledge:

{vet_knowledge}

Pet Information

Pet Type: {pet}

Breed: {breed}

Age: {age} years

Symptoms:
{symptoms}

You are an experienced veterinarian.

Based on ONLY the symptoms provided,

Generate a structured report with the following sections:

## Possible Conditions

## Severity Level
Choose ONLY one:
LOW
MEDIUM
HIGH
CRITICAL

## Possible Causes

## Home Care Advice

## When to Visit a Veterinarian

## Disclaimer

Do not provide a definite diagnosis.

Clearly mention uncertainty whenever appropriate.
"""