import pytest
from scrape.domain.objects.scrapeRequest import ScrapeRequest
from scrape.domain.objects.url import Url
from scrape.domain.objects.sortKey import SortKey


def test_scraperequest_creation():
    urls = {Url(url="https://example.com"), Url(url="https://test.com")}
    sort_key = SortKey(name="searchType", value="product")
    metadata = {"category": "electronics", "priority": 1}
    
    request = ScrapeRequest(
        external_job_id="job123",
        batchNumber=1,
        sortKey=sort_key,
        enableBM25Filter=True,
        filterKeywordsPath="keywords.txt",
        urls=urls,
        metaData=metadata
    )
    
    assert request.external_job_id == "job123"
    assert request.batchNumber == 1
    assert request.sortKey == sort_key
    assert request.enableBM25Filter is True
    assert request.filterKeywordsPath == "keywords.txt"
    assert request.urls == urls
    assert request.metaData == metadata


def test_scraperequest_to_serializable_dict():
    urls = {Url(url="https://example.com")}
    sort_key = SortKey(name="searchType", value="product")
    metadata = {"category": "electronics"}
    
    request = ScrapeRequest(
        external_job_id="job123",
        batchNumber=1,
        sortKey=sort_key,
        enableBM25Filter=False,
        filterKeywordsPath="",
        urls=urls,
        metaData=metadata
    )
    
    result = request.to_serializable_dict()
    
    assert result["external_job_id"] == "job123"
    assert result["batchNumber"] == 1
    assert result["enableBM25Filter"] is False
    assert result["filterKeywordsPath"] == ""
    assert result["metaData"] == metadata
    assert "urls" in result
    assert "sortKey" in result
    assert isinstance(result["urls"], list)
    assert isinstance(result["sortKey"], dict)


def test_scraperequest_urls_serialization():
    urls = {
        Url(url="https://example.com"),
        Url(url="https://test.com", pdfUrl="https://test.com/doc.pdf")
    }
    sort_key = SortKey(name="type", value="web")
    
    request = ScrapeRequest(
        external_job_id="job123",
        batchNumber=1,
        sortKey=sort_key,
        enableBM25Filter=True,
        filterKeywordsPath="filter.txt",
        urls=urls,
        metaData={}
    )
    
    result = request.to_serializable_dict()
    serialized_urls = result["urls"]
    
    assert len(serialized_urls) == 2
    assert all(isinstance(url_dict, dict) for url_dict in serialized_urls)
    assert all("url" in url_dict for url_dict in serialized_urls)


def test_scraperequest_sortkey_serialization():
    sort_key = SortKey(name="searchType", value="product")
    
    request = ScrapeRequest(
        external_job_id="job123",
        batchNumber=1,
        sortKey=sort_key,
        enableBM25Filter=False,
        filterKeywordsPath="",
        urls={Url(url="https://example.com")},
        metaData={}
    )
    
    result = request.to_serializable_dict()
    serialized_sort_key = result["sortKey"]
    
    assert serialized_sort_key == {"name": "searchType", "value": "product"}


def test_scraperequest_with_empty_metadata():
    request = ScrapeRequest(
        external_job_id="job123",
        batchNumber=1,
        sortKey=SortKey(name="type", value="web"),
        enableBM25Filter=False,
        filterKeywordsPath="",
        urls={Url(url="https://example.com")},
        metaData={}
    )
    
    assert request.metaData == {}


def test_scraperequest_with_nested_metadata():
    nested_metadata = {
        "config": {
            "timeout": 30,
            "retries": 3
        },
        "tags": ["urgent", "priority"]
    }
    
    request = ScrapeRequest(
        external_job_id="job123",
        batchNumber=1,
        sortKey=SortKey(name="type", value="web"),
        enableBM25Filter=True,
        filterKeywordsPath="keywords.txt",
        urls={Url(url="https://example.com")},
        metaData=nested_metadata
    )
    
    assert request.metaData == nested_metadata
    
    result = request.to_serializable_dict()
    assert result["metaData"] == nested_metadata
