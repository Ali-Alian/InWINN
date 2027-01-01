"""Everything the backend says to people, in English, Arabic and Persian.

The English sentence is written in the code. Its translations are in locales/ar.json and
locales/fa.json, with the English sentence as the key. A missing one stays English.
"""
import json
from pathlib import Path

from fastapi import Request

LANGUAGES = ("en", "ar", "fa")
TEXTS = {
    language: json.loads((Path(__file__).parent / "locales" / f"{language}.json").read_text("utf-8"))
    for language in LANGUAGES if language != "en"
}


def say(sentence: str, language: str | None, **values) -> str:
    """say("Hello {name},", "fa", name="Ali")"""
    return TEXTS.get(language, {}).get(sentence, sentence).format(**values)


def language_of(request: Request) -> str:
    """The language of the website. It sends it along with everything that it asks for."""
    language = request.headers.get("accept-language", "")[:2].lower()
    return language if language in LANGUAGES else "en"
