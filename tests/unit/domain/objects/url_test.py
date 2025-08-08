import pytest
from scrape.domain.objects.url import Url


def test_url_creation_with_required_fields():
    url = Url(url="https://example.com")
    assert url.url == "https://example.com"
    assert url.pdfUrl is None


def test_url_creation_with_pdf_url():
    url = Url(url="https://example.com", pdfUrl="https://example.com/doc.pdf")
    assert url.url == "https://example.com"
    assert url.pdfUrl == "https://example.com/doc.pdf"


def test_url_is_frozen():
    url = Url(url="https://example.com")
    with pytest.raises(AttributeError):
        url.url = "https://different.com"


def test_url_equality():
    url1 = Url(url="https://example.com")
    url2 = Url(url="https://example.com")
    url3 = Url(url="https://different.com")
    url4 = Url(url="https://example.com", pdfUrl="https://example.com/doc.pdf")
    
    assert url1 == url2
    assert url1 != url3
    assert url1 != url4


def test_url_hashable():
    url1 = Url(url="https://example.com")
    url2 = Url(url="https://example.com")
    url3 = Url(url="https://different.com")
    
    url_set = {url1, url2, url3}
    assert len(url_set) == 2
