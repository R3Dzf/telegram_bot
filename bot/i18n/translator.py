from __future__ import annotations

import html
from typing import Any

from bot.i18n.ar import STRINGS as AR_STRINGS
from bot.i18n.en import STRINGS as EN_STRINGS
from bot.i18n.fr import STRINGS as FR_STRINGS

SUPPORTED_LANGS = ("ar", "en", "fr")

_CATALOGS: dict[str, dict[str, str]] = {
    "ar": AR_STRINGS,
    "en": EN_STRINGS,
    "fr": FR_STRINGS,
}

# Unicode BiDi control characters:
# FSI (\u2068) + PDI (\u2069) safely isolate LTR/mixed spans (usernames, numbers, titles, URLs) inside RTL text.
# RLM (\u200f) anchors Arabic lines that begin with an emoji, number, or Latin token.
FSI = "\u2068"
PDI = "\u2069"
RLM = "\u200f"

# Placeholder names that hold raw URLs, already-formatted multiline blocks, or HTML snippets
# and must NOT be wrapped in FSI/PDI.
_RAW_PLACEHOLDERS = {
    "url",
    "link",
    "ref_link",
    "items",
    "history",
    "channels",
    "packages",
    "details",
    "text",
    "earners",
    "referrers",
    "next_info",
}


def escape_html(value: Any) -> str:
    return html.escape(str(value), quote=True)


def bidi_isolate(value: Any) -> str:
    """Wrap a dynamic token in Unicode First-Strong Isolate so it never scrambles RTL prose."""
    return f"{FSI}{value}{PDI}"


def normalize_lang(lang: str | None) -> str:
    if lang and lang.lower() in _CATALOGS:
        return lang.lower()
    return "ar"


def t(lang: str | None, key: str, /, **kwargs: Any) -> str:
    """Translate `key` into `lang` with automatic RTL BiDi isolation for Arabic."""
    code = normalize_lang(lang)
    catalog = _CATALOGS[code]
    template = catalog.get(key) or EN_STRINGS.get(key) or key

    if not kwargs:
        return template

    formatted_kwargs: dict[str, Any] = {}
    for k, v in kwargs.items():
        if code == "ar" and k not in _RAW_PLACEHOLDERS and isinstance(v, (str, int, float)):
            formatted_kwargs[k] = bidi_isolate(v)
        else:
            formatted_kwargs[k] = v

    return template.format(**formatted_kwargs)
