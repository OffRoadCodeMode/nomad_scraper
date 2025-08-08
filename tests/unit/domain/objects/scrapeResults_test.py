import pytest
from datetime import datetime, timezone
from scrape.domain.objects.scrapeResults import ScrapeResults
from scrape.domain.objects.urlResult import UrlResult


def test_scraperesults_creation_with_results():
    results = [
        UrlResult(url="https://example.com", success=True, content="content1"),
        UrlResult(url="https://test.com", success=False, errorMessage="Failed")
    ]
    scrape_results = ScrapeResults(results=results)
    
    assert scrape_results.results == results
    assert len(scrape_results.results) == 2
    assert isinstance(scrape_results.timestamp, datetime)
    assert scrape_results.timestamp.tzinfo == timezone.utc


def test_scraperesults_creation_with_empty_results():
    scrape_results = ScrapeResults(results=[])
    
    assert scrape_results.results == []
    assert len(scrape_results.results) == 0
    assert isinstance(scrape_results.timestamp, datetime)


def test_scraperesults_timestamp_is_utc():
    results = [UrlResult(url="https://example.com", success=True)]
    scrape_results = ScrapeResults(results=results)
    
    assert scrape_results.timestamp.tzinfo == timezone.utc


def test_scraperesults_timestamp_is_recent():
    before = datetime.now(timezone.utc)
    results = [UrlResult(url="https://example.com", success=True)]
    scrape_results = ScrapeResults(results=results)
    after = datetime.now(timezone.utc)
    
    assert before <= scrape_results.timestamp <= after
