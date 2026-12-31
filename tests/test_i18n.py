"""
tests/test_i18n.py
Tests para sa language detection at switching.
"""

from sangaylikha import i18n, locales  # noqa: F401


def test_i18n_switch_language():
    i18n.set_language("en")
    assert "Created" in i18n._("success.created", path="x")
    i18n.set_language("fil")
    assert "Nalikha" in i18n._("success.created", path="x")


def test_detect_language_default_is_fil(monkeypatch):
    """Walang LNDH_LANG → Filipino (Filipino-first default)."""
    monkeypatch.delenv("LNDH_LANG", raising=False)
    assert i18n.detect_language() == "fil"


def test_detect_language_lndh_lang_override(monkeypatch):
    """LNDH_LANG=en → English (explicit override)."""
    monkeypatch.setenv("LNDH_LANG", "en")
    assert i18n.detect_language() == "en"


def test_detect_language_ignores_system_lang(monkeypatch):
    """System locale vars ay hindi nakakaapekto — LNDH_LANG lang ang override."""
    monkeypatch.delenv("LNDH_LANG", raising=False)
    monkeypatch.setenv("LANG", "en_US.UTF-8")
    monkeypatch.setenv("LC_ALL", "en_US.UTF-8")
    monkeypatch.setenv("LC_MESSAGES", "en_US")
    monkeypatch.setenv("LANGUAGE", "en")
    assert i18n.detect_language() == "fil"
