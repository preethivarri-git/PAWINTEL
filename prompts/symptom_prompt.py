def build_symptom_prompt(
    web_research,
    pet,
    breed,
    age,
    symptoms
):
    return f"""
Web Research:

{web_research}

Pet Information

Pet Type: {pet}

Breed: {breed}

Age: {age} years

Reported Symptoms:
{symptoms}

You are an AI veterinary health assistant.

Use the web research above as supporting information when analyzing
the reported symptoms.

Based on the pet information, reported symptoms, and relevant
web research, generate a structured health assessment.

Provide the following sections:

## Possible Conditions

List possible health conditions or concerns that may be associated
with the reported symptoms.

Do not claim that any condition is confirmed.

## Severity Level

Choose ONLY one:

LOW
MEDIUM
HIGH
CRITICAL

Briefly explain why this severity level was selected.

## Possible Causes

Explain possible causes or contributing factors.

## Home Care Advice

Provide safe, general supportive-care suggestions that may be
appropriate while monitoring the pet.

Do not recommend prescription medication or specific drug dosages.

## When to Visit a Veterinarian

Clearly explain warning signs and situations where veterinary
attention should be sought.

For potentially life-threatening or emergency situations,
start the relevant warning with:

🚨 EMERGENCY:

For situations requiring prompt veterinary attention, use:

⚠️ VETERINARY ATTENTION NEEDED:

## Disclaimer

**⚠️ DISCLAIMER**

This assessment is for educational guidance only and is not a
veterinary diagnosis or a substitute for professional veterinary care.
"""