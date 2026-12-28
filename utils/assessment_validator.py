import re


REQUIRED_SECTIONS = (
    "Possible Health Concerns",
    "Severity Level",
    "Why This May Be Happening",
    "What You Can Do Now",
    "When to See a Veterinarian",
    "Important Disclaimer",
)


def _normalize_heading(heading):
    """Normalize a Markdown heading for exact title comparison."""
    return re.sub(r"[^a-z0-9]+", " ", heading.lower()).strip()


def validate_assessment(response_text):
    """Check whether an AI assessment contains all required, non-empty sections.

    This validates response structure only. It does not verify medical
    accuracy, safety, or whether the advice is appropriate for a pet.
    """
    if not isinstance(response_text, str) or not response_text.strip():
        return {
            "is_valid": False,
            "missing_sections": list(REQUIRED_SECTIONS),
            "empty_sections": [],
            "error": "The AI response was empty or was not text.",
        }

    expected = {_normalize_heading(name): name for name in REQUIRED_SECTIONS}
    found = {}

    lines = response_text.splitlines()

    for index, line in enumerate(lines):
        match = re.match(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        if not match:
            continue

        normalized = _normalize_heading(match.group(1))
        if normalized in expected:
            found[expected[normalized]] = index

    missing_sections = [
        section for section in REQUIRED_SECTIONS if section not in found
    ]
    empty_sections = []

    for section, start_index in found.items():
        content_lines = []

        for line in lines[start_index + 1:]:
            if re.match(r"^\s{0,3}#{1,6}\s+", line):
                break
            content_lines.append(line)

        if not "\n".join(content_lines).strip():
            empty_sections.append(section)

    return {
        "is_valid": not missing_sections and not empty_sections,
        "missing_sections": missing_sections,
        "empty_sections": empty_sections,
        "error": None,
    }
