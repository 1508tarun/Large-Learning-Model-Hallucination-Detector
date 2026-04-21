from src.preprocessing import clean_text, tokenize


def test_clean_text_basic():
    text = "Hello, WORLD!!!   123"
    assert clean_text(text) == "hello world 123"


def test_tokenize_basic():
    tokens = tokenize("A quick, brown fox.")
    assert tokens == ["a", "quick", "brown", "fox"]

