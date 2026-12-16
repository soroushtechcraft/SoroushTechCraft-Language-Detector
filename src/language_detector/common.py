from __future__ import annotations


def language_name(code: str) -> str:
    """Return a human-readable English language name for an ISO-like code."""
    try:
        import langcodes

        name = langcodes.Language.get(code).display_name("en")
        return name if name and name.lower() != "unknown language" else code
    except (ImportError, ValueError, LookupError):
        return code


def normalize_language_code(label: str) -> str:
    """Convert FastText labels such as __label__en to a language code."""
    return label.removeprefix("__label__").strip().lower()
