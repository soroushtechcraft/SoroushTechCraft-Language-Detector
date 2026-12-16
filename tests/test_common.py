from language_detector.common import language_name, normalize_language_code


def test_normalize_fasttext_label():
    assert normalize_language_code("__label__en") == "en"


def test_normalize_plain_code():
    assert normalize_language_code("FA") == "fa"


def test_language_name_returns_readable_value():
    assert language_name("en").lower() == "english"


def test_unknown_language_code_is_preserved():
    assert language_name("not-a-real-code") == "not-a-real-code"
