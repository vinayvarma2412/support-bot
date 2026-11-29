import re
from pathlib import Path
from typing import Callable

from .knowledge import find_passage


GREETING = "Hi! How can I help you today?"
ACKNOWLEDGMENT = "Got it. Let me know if you have another question."
THANKS_REPLY = "You're welcome!"

SMALL_TALK_REPLIES = {
    "hi": GREETING,
    "hello": GREETING,
    "hey": GREETING,
    "hi there": GREETING,
    "ok": ACKNOWLEDGMENT,
    "okay": ACKNOWLEDGMENT,
    "got it": ACKNOWLEDGMENT,
    "thanks": THANKS_REPLY,
    "thank you": THANKS_REPLY,
    "okay thanks": THANKS_REPLY,
}


def answer_question(
    question: str,
    knowledge_folder: Path,
    ask_model: Callable[[str, str], dict],
) -> dict:
    """Handle small talk, then look in the project's knowledge folder for answers."""
    normalized_question = " ".join(re.findall(r"\w+", question.casefold()))
    reply = SMALL_TALK_REPLIES.get(normalized_question)
    if reply is not None:
        return {"decision": "answer", "message": reply}

    passage = find_passage(question, knowledge_folder)
    if passage is None:
        return {"decision": "handoff", "message": "No matching passage found."}

    result = ask_model(question, passage.text)
    if result["decision"] == "answer":
        return {**result, "source_file": passage.file, "source_section": passage.section}
    return result
