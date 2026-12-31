from __future__ import annotations

import string

from bot.i18n.ar import STRINGS as AR
from bot.i18n.en import STRINGS as EN
from bot.i18n.fr import STRINGS as FR
from bot.i18n.translator import FSI, PDI, RLM, SUPPORTED_LANGS, t


def _extract_placeholders(template: str) -> set[str]:
    formatter = string.Formatter()
    return {field_name for _, field_name, _, _ in formatter.parse(template) if field_name is not None}


def test_exact_key_parity_across_all_languages():
    ar_keys = set(AR.keys())
    en_keys = set(EN.keys())
    fr_keys = set(FR.keys())

    assert ar_keys == en_keys, f"AR vs EN mismatch: {ar_keys ^ en_keys}"
    assert ar_keys == fr_keys, f"AR vs FR mismatch: {ar_keys ^ fr_keys}"
    assert len(ar_keys) > 100


def test_exact_placeholder_parity_across_all_languages():
    for key in EN:
        ar_ph = _extract_placeholders(AR[key])
        en_ph = _extract_placeholders(EN[key])
        fr_ph = _extract_placeholders(FR[key])
        assert ar_ph == en_ph, f"Placeholder mismatch in AR for '{key}': {ar_ph} != {en_ph}"
        assert fr_ph == en_ph, f"Placeholder mismatch in FR for '{key}': {fr_ph} != {en_ph}"


def test_arabic_rtl_bidi_isolation():
    rendered = t("ar", "welcome_new", name="Ahmed_99", points=250)
    assert RLM in rendered
    assert f"{FSI}Ahmed_99{PDI}" in rendered
    assert f"{FSI}250{PDI}" in rendered


def test_all_languages_render_every_template():
    for lang in SUPPORTED_LANGS:
        for key in EN:
            placeholders = _extract_placeholders(EN[key])
            kwargs = {ph: "sample_123" for ph in placeholders}
            rendered = t(lang, key, **kwargs)
            assert isinstance(rendered, str) and len(rendered) > 0
