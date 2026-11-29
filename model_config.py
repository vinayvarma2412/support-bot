import os
from pathlib import Path

from support_bot.openai_provider import ask_openai


PROJECT_FOLDER = Path(__file__).resolve().parent


class ModelConfigurationError(RuntimeError):
    pass


def ask_model(question: str, passage: str) -> dict:
    try:
        from dotenv import dotenv_values
    except ImportError as exc:
        raise ModelConfigurationError("Install dependencies using support-bot/requirements.txt.") from exc

    config = dotenv_values(PROJECT_FOLDER / ".env")
    api_key = os.environ.get("OPENAI_API_KEY") or config.get("OPENAI_API_KEY")
    if not api_key:
        raise ModelConfigurationError("Set OPENAI_API_KEY in support-bot/.env to try a matching question.")

    model = os.environ.get("OPENAI_MODEL") or config.get("OPENAI_MODEL") or "gpt-6-luna"
    return ask_openai(question, passage, api_key=api_key, model=model)
