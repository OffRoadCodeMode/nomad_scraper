import pytest
from scrape.domain.objects.sortKey import SortKey


def test_sortkey_creation():
    sort_key = SortKey(name="searchType", value="product")
    assert sort_key.name == "searchType"
    assert sort_key.value == "product"


def test_sortkey_equality():
    sort_key1 = SortKey(name="searchType", value="product")
    sort_key2 = SortKey(name="searchType", value="product")
    sort_key3 = SortKey(name="searchType", value="service")
    sort_key4 = SortKey(name="category", value="product")
    
    assert sort_key1 == sort_key2
    assert sort_key1 != sort_key3
    assert sort_key1 != sort_key4


def test_sortkey_string_representation():
    sort_key = SortKey(name="searchType", value="product")
    expected = "SortKey(name='searchType', value='product')"
    assert str(sort_key) == expected


def test_sortkey_with_empty_values():
    sort_key = SortKey(name="", value="")
    assert sort_key.name == ""
    assert sort_key.value == ""


def test_sortkey_with_special_characters():
    sort_key = SortKey(name="meta.data", value="test+value")
    assert sort_key.name == "meta.data"
    assert sort_key.value == "test+value"
