import os
from openai import OpenAI

from dotenv import load_dotenv

load_dotenv()

_client = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    return _client


def check_input(text: str) -> dict:
    try:
        result = _get_client().moderations.create(
            model="omni-moderation-latest",
            input=text,
        ).results[0]
    except Exception:
        return {"flagged": True, "categories": [], "error": True}

    categories = [name for name, hit in result.categories.model_dump().items() if hit]
    return {"flagged": result.flagged, "categories": categories, "error": False}
