from prompts.follow_up_prompt import build_follow_up_prompt
from utils.conversation import (
    can_ask_follow_up,
    complete_conversation,
    process_follow_up_response,
)


def generate_follow_up_response(
    pet,
    breed,
    age,
    conversation_state,
    model_client=None,
):
    """Ask Gemini for the next question and validate its response.

    A model client can be injected for tests. In normal app use, the existing
    lazy Gemini model is imported only when this function is called.
    """
    if not can_ask_follow_up(conversation_state):
        raise ValueError("This conversation is not ready for a follow-up question.")

    if model_client is None:
        from utils.gemini import model as model_client

    try:
        prompt = build_follow_up_prompt(
            pet=pet,
            breed=breed,
            age=age,
            conversation_state=conversation_state,
        )
        response = model_client.generate_content(prompt)
        response_text = getattr(response, "text", None)
    except Exception:
        completed = complete_conversation(
            conversation_state,
            reason="question_generation_failed",
        )
        return {"status": "complete", "state": completed}

    return process_follow_up_response(conversation_state, response_text)
