import re
from copy import deepcopy


MAX_FOLLOW_UP_QUESTIONS = 4

# This is a precautionary keyword screen, not a complete veterinary triage
# system. Keep phrases broad enough to recognise common owner wording, while
# relying on clause-level context checks to avoid simple negation false alarms.
_URGENT_PATTERNS = (
    r"trouble breathing",
    r"difficulty breathing",
    r"labored breathing",
    r"struggling to breathe",
    r"cannot breathe",
    r"can't breathe",
    r"gasping for air",
    r"choking",
    r"suffocating",
    r"unconscious",
    r"unresponsive",
    r"collapsed",
    r"collapse",
    r"seizure",
    r"convulsion",
    r"severe bleeding",
    r"bleeding heavily",
    r"won't stop bleeding",
    r"will not stop bleeding",
    r"blood won't stop",
    r"blood will not stop",
    r"poison(?:ing|ed)?",
    r"toxic(?: substance| plant| food)?",
    r"hit by (?:a )?car",
    r"hit by (?:a )?vehicle",
    r"run over",
    r"blue gums",
    r"pale gums",
    r"white gums",
    r"blue tongue",
    r"pale tongue",
    r"heatstroke",
    r"heat stroke",
    r"unable to urinate",
    r"cannot urinate",
    r"can't urinate",
    r"unable to pee",
    r"cannot pee",
    r"can't pee",
    r"straining to urinate",
    r"straining to pee",
)
_URGENT_REGEX = re.compile(
    r"(?<![a-z])(?:" + "|".join(_URGENT_PATTERNS) + r")(?![a-z])",
    re.IGNORECASE,
)

# A clause boundary prevents a denial in one clause from suppressing a
# separate warning sign later in the sentence.
_CLAUSE_BREAK_REGEX = re.compile(
    r"[,;.!?\n]|\b(?:but|however|yet|although|though|now|instead)\b",
    re.IGNORECASE,
)

# Only explicit denials suppress a match. Uncertainty such as "not sure if"
# is intentionally NOT treated as a denial and therefore remains cautious.
_EXPLICIT_NEGATION_REGEXES = (
    re.compile(r"\bno\s+(?:(?:signs?|evidence)\s+of\s+)?$", re.IGNORECASE),
    re.compile(r"\bnot\s+$", re.IGNORECASE),
    re.compile(
        r"\b(?:does not|doesn't|did not|didn't|is not|isn't|are not|aren't|"
        r"has not|hasn't|have not|haven't)\s+$",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:does not have|doesn't have|did not have|didn't have|"
        r"is not experiencing|isn't experiencing|is not having|isn't having|"
        r"are not experiencing|aren't experiencing|are not having|aren't having)"
        r"\s+$",
        re.IGNORECASE,
    ),
    re.compile(r"\bwithout\s+(?:(?:any\s+)?(?:signs?|evidence)\s+of\s+)?$", re.IGNORECASE),
    re.compile(r"\bdenies\s+$", re.IGNORECASE),
    re.compile(r"\bno longer\s+$", re.IGNORECASE),
)


def _is_explicitly_negated(text, match_start):
    """Check for a clear denial immediately before a warning phrase."""
    preceding_text = text[:match_start]
    boundaries = list(_CLAUSE_BREAK_REGEX.finditer(preceding_text))
    clause_start = boundaries[-1].end() if boundaries else 0
    current_clause = preceding_text[clause_start:]

    return any(
        pattern.search(current_clause)
        for pattern in _EXPLICIT_NEGATION_REGEXES
    )


def has_urgent_warning_signs(text):
    """Return True for recognised urgent phrases not explicitly denied.

    Context handling is deliberately conservative: uncertain wording is
    treated as a possible warning sign. A False result does not establish
    that a pet is safe and must never replace veterinary advice.
    """
    if not isinstance(text, str) or not text.strip():
        return False

    for match in _URGENT_REGEX.finditer(text):
        if not _is_explicitly_negated(text, match.start()):
            return True

    return False


def start_conversation(initial_symptoms):
    """Create isolated state for one symptom-assessment conversation."""
    if not isinstance(initial_symptoms, str) or not initial_symptoms.strip():
        raise ValueError("Initial symptoms must be a non-empty string.")

    urgent = has_urgent_warning_signs(initial_symptoms)
    return {
        "initial_symptoms": initial_symptoms.strip(),
        "questions": [],
        "pending_question": None,
        "is_complete": urgent,
        "urgent": urgent,
        "completion_reason": "urgent_warning_sign" if urgent else None,
    }


def can_ask_follow_up(state):
    """Check whether another follow-up question may be asked."""
    if not isinstance(state, dict):
        return False

    return (
        not state.get("is_complete", True)
        and not state.get("urgent", True)
        and state.get("pending_question") is None
        and len(state.get("questions", [])) < MAX_FOLLOW_UP_QUESTIONS
    )


def set_pending_question(state, question):
    """Store one validated question while waiting for the pet owner's answer.

    Returns a new state dictionary and never changes the supplied state.
    """
    if not isinstance(state, dict) or "questions" not in state:
        raise ValueError("A valid conversation state is required.")
    if not can_ask_follow_up(state):
        raise ValueError("A follow-up question cannot be set right now.")
    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question must be a non-empty string.")

    question_text = question.strip()
    normalized_question = " ".join(question_text.casefold().split())
    existing_questions = {
        " ".join(item["question"].casefold().split())
        for item in state["questions"]
    }
    if normalized_question in existing_questions:
        raise ValueError("This question has already been asked.")

    updated = deepcopy(state)
    updated["pending_question"] = question_text
    return updated


def add_follow_up_answer(state, question, answer):
    """Record one question/answer pair and update completion state.

    Returns a new state dictionary; the supplied state is not mutated.
    Duplicate questions are rejected to prevent repetitive conversations.
    """
    if not isinstance(state, dict) or "questions" not in state:
        raise ValueError("A valid conversation state is required.")
    if (
        state.get("is_complete", True)
        or state.get("urgent", True)
        or len(state.get("questions", [])) >= MAX_FOLLOW_UP_QUESTIONS
    ):
        raise ValueError("This conversation cannot accept another answer.")
    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question must be a non-empty string.")
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("Answer must be a non-empty string.")

    normalized_question = " ".join(question.casefold().split())
    pending_question = state.get("pending_question")
    if pending_question is not None:
        normalized_pending = " ".join(pending_question.casefold().split())
        if normalized_question != normalized_pending:
            raise ValueError("The answer must match the pending question.")

    existing_questions = {
        " ".join(item["question"].casefold().split())
        for item in state["questions"]
    }
    if normalized_question in existing_questions:
        raise ValueError("This question has already been asked.")

    updated = deepcopy(state)
    answer_text = answer.strip()
    updated["questions"].append({
        "question": question.strip(),
        "answer": answer_text,
    })
    updated["pending_question"] = None

    if has_urgent_warning_signs(answer_text):
        updated["urgent"] = True
        updated["is_complete"] = True
        updated["completion_reason"] = "urgent_warning_sign"
    elif len(updated["questions"]) >= MAX_FOLLOW_UP_QUESTIONS:
        updated["is_complete"] = True
        updated["completion_reason"] = "question_limit_reached"

    return updated


def answer_pending_question(state, answer):
    """Record an answer against the currently pending question."""
    if not isinstance(state, dict) or not state.get("pending_question"):
        raise ValueError("There is no pending follow-up question.")

    return add_follow_up_answer(
        state,
        state["pending_question"],
        answer,
    )


def complete_conversation(state, reason="sufficient_information"):
    """Mark the conversation complete when enough information is available."""
    if not isinstance(state, dict) or "questions" not in state:
        raise ValueError("A valid conversation state is required.")
    if state.get("urgent"):
        return deepcopy(state)
    if reason not in {
        "sufficient_information",
        "question_limit_reached",
        "question_generation_failed",
    }:
        raise ValueError("Unsupported conversation completion reason.")

    updated = deepcopy(state)
    updated["is_complete"] = True
    updated["pending_question"] = None
    updated["completion_reason"] = reason
    return updated


def process_follow_up_response(state, response):
    """Validate Gemini's response and either store one question or finish.

    Invalid, empty, or repeated model output ends follow-up collection so the
    application can continue to the existing assessment instead of looping.
    """
    if not can_ask_follow_up(state):
        raise ValueError("This conversation is not ready for an AI question.")

    if not isinstance(response, str) or not response.strip():
        completed = complete_conversation(
            state,
            reason="question_generation_failed",
        )
        return {"status": "complete", "state": completed}

    response_text = response.strip()

    if response_text.upper() == "SUFFICIENT_INFORMATION":
        completed = complete_conversation(
            state,
            reason="sufficient_information",
        )
        return {"status": "complete", "state": completed}

    valid_question = (
        len(response_text) <= 240
        and "\n" not in response_text
        and response_text.endswith("?")
        and response_text.count("?") == 1
        and not response_text.startswith(("-", "*", "•"))
        and not re.match(r"^\d+[.)]\s", response_text)
    )

    if not valid_question:
        completed = complete_conversation(
            state,
            reason="question_generation_failed",
        )
        return {"status": "complete", "state": completed}

    try:
        updated = set_pending_question(state, response_text)
    except ValueError:
        completed = complete_conversation(
            state,
            reason="question_generation_failed",
        )
        return {"status": "complete", "state": completed}

    return {"status": "question", "state": updated}


def build_symptom_context(state):
    """Format the initial symptoms and collected answers for the final prompt."""
    if not isinstance(state, dict) or "initial_symptoms" not in state:
        raise ValueError("A valid conversation state is required.")

    lines = ["Initial symptoms:", state["initial_symptoms"]]
    if state.get("questions"):
        lines.append("\nFollow-up questions and pet-owner answers:")
        for index, item in enumerate(state["questions"], start=1):
            lines.append(f"{index}. Question: {item['question']}")
            lines.append(f"   Answer: {item['answer']}")

    return "\n".join(lines)
