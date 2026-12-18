"""Translations for the interactive UI. Keep serialized identifiers unchanged."""

import json
from functools import lru_cache
from pathlib import Path

from pooltool.config import settings

LANGUAGES = {"en_US": "English", "zh_CN": "简体中文"}


def language() -> str:
    code = settings.system.language
    return code if code in LANGUAGES else "en_US"


@lru_cache(maxsize=len(LANGUAGES))
def _catalog(code: str) -> dict[str, str]:
    path = Path(__file__).with_name(f"{code}.json")
    return json.loads(path.read_text(encoding="utf-8"))


def tr(key: str, *, default: str | None = None, **values: object) -> str:
    """Look up a UI string, falling back to English and then the supplied label."""
    text = _catalog(language()).get(key)
    if text is None:
        text = _catalog("en_US").get(key, default if default is not None else key)
    return text.format(**values) if values else text
