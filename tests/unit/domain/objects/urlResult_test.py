import pytest
from scrape.domain.objects.urlResult import UrlResult


def test_urlresult_creation_with_defaults():
    result = UrlResult(url="https://example.com")
    assert result.url == "https://example.com"
    assert result.pdfUrl is None
    assert result.timestamp == ""
    assert result.success is False
    assert result.content is None
    assert result.storage_path is None
    assert result.errorMessage is None
    assert result.media_count is None
    assert result.attempts == 0
    assert result.error is False


def test_urlresult_creation_with_all_fields():
    result = UrlResult(
        url="https://example.com",
        pdfUrl="https://example.com/doc.pdf",
        timestamp="2024-01-01T00:00:00Z",
        success=True,
        content="scraped content",
        storage_path="s3://bucket/path",
        errorMessage=None,
        media_count=True,
        attempts=1,
        error=False
    )
    assert result.url == "https://example.com"
    assert result.pdfUrl == "https://example.com/doc.pdf"
    assert result.timestamp == "2024-01-01T00:00:00Z"
    assert result.success is True
    assert result.content == "scraped content"
    assert result.storage_path == "s3://bucket/path"
    assert result.errorMessage is None
    assert result.media_count is True
    assert result.attempts == 1
    assert result.error is False


def test_urlresult_failed_result():
    result = UrlResult(
        url="https://example.com",
        timestamp="2024-01-01T00:00:00Z",
        success=False,
        errorMessage="Connection timeout",
        attempts=3,
        error=True
    )
    assert result.success is False
    assert result.errorMessage == "Connection timeout"
    assert result.attempts == 3
    assert result.error is True


def test_urlresult_is_frozen():
    result = UrlResult(url="https://example.com")
    with pytest.raises(AttributeError):
        result.success = True


def test_urlresult_equality():
    result1 = UrlResult(url="https://example.com", success=True)
    result2 = UrlResult(url="https://example.com", success=True)
    result3 = UrlResult(url="https://example.com", success=False)
    
    assert result1 == result2
    assert result1 != result3


def test_urlresult_inherits_from_url():
    from scrape.domain.objects.url import Url
    result = UrlResult(url="https://example.com")
    assert isinstance(result, Url)
