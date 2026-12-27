import re


SEVERITY_LEVELS = {"LOW", "MEDIUM", "HIGH", "CRITICAL"}


def extract_severity(response_text):
    """Extract a severity label from the model's designated severity section.

    Returns one of LOW, MEDIUM, HIGH, CRITICAL, or None when the
    response does not contain a recognizable severity value.
    """
    if not isinstance(response_text, str) or not response_text.strip():
        return None

    section_match = re.search(
        r"^\s{0,3}#{0,6}\s*(?:🚦\s*)?(?:Severity Level|Risk Level)\b"
        r"([^#]*?)(?=^\s{0,3}#{1,6}\s|\Z)",
        response_text,
        re.IGNORECASE | re.MULTILINE | re.DOTALL,
    )

    if not section_match:
        return None

    severity_match = re.search(
        r"\b(LOW|MEDIUM|HIGH|CRITICAL)\b",
        section_match.group(1),
        re.IGNORECASE,
    )

    if not severity_match:
        return None

    severity = severity_match.group(1).upper()
    return severity if severity in SEVERITY_LEVELS else None
