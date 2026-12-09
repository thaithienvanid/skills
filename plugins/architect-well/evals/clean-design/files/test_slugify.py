import pytest
from slugify import slugify


def test_basic_title():
    assert slugify("Hello, World!") == "hello-world"


def test_unicode_accents():
    assert slugify("Café & Crème Brûlée") == "cafe-creme-brulee"


def test_collapses_whitespace_and_punctuation():
    assert slugify("  --A   B---C--  ") == "a-b-c"


def test_empty_or_non_alnum_raises():
    with pytest.raises(ValueError):
        slugify("   ")
    with pytest.raises(ValueError):
        slugify("!!!")


def test_non_string_raises():
    with pytest.raises(TypeError):
        slugify(123)  # type: ignore[arg-type]
