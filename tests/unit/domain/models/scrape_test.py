import pytest
from scrape.domain.models.scrape import Scrape
from scrape.domain.models.IScrape import IScrape
from scrape.domain.events.concrete.Scraped import Scraped
from scrape.domain.events.concrete.ScrapeStored import ScrapeStored
from tests.factories.domain_factories import ScrapeRequestFactory, ScrapeResultsFactory, UrlFactory, SortKeyFactory
from tests.factories.infrastructure_factories import InfrastructureFactory


def test_scrape_inherits_from_iscrape():
    scrape_request = ScrapeRequestFactory.create()
    scrape = Scrape(scrape_request)
    assert isinstance(scrape, IScrape)


@pytest.mark.asyncio
async def test_scrape_doscrape_generates_scraped_event():
    scrape_request = ScrapeRequestFactory.create()
    scrape = Scrape(scrape_request)
    fake_scraper = InfrastructureFactory.create_fake_scraper()
    
    await scrape.doScrape(fake_scraper)
    
    # The fake scraper calls storeResults which generates ScrapeStored event,
    # then doScrape generates Scraped event, so we expect 2 events total
    assert len(scrape.events) == 2
    assert isinstance(scrape.events[0], ScrapeStored)
    assert isinstance(scrape.events[1], Scraped)
    assert scrape.events[1].external_job_id == scrape.external_job_id
    assert fake_scraper.scrape_called is True


def test_scrape_get_urls_returns_url_strings():
    urls = UrlFactory.create_set(["https://example.com", "https://test.com"])
    scrape_request = ScrapeRequestFactory.create(urls=urls)
    scrape = Scrape(scrape_request)
    
    url_list = scrape.getUrls()
    
    assert isinstance(url_list, list)
    assert len(url_list) == 2
    assert "https://example.com" in url_list
    assert "https://test.com" in url_list


def test_scrape_get_filter_keywords_when_disabled():
    scrape_request = ScrapeRequestFactory.create(enable_bm25_filter=False)
    scrape = Scrape(scrape_request)
    
    keywords = scrape.getFilterKeywords()
    
    assert keywords == ""


def test_scrape_get_filter_keywords_with_string_value():
    metadata = {"searchTerms": "electronics gadgets"}
    scrape_request = ScrapeRequestFactory.create(
        enable_bm25_filter=True,
        filter_keywords_path="metaData.searchTerms",
        metadata=metadata
    )
    scrape = Scrape(scrape_request)
    
    keywords = scrape.getFilterKeywords()
    
    assert keywords == "electronics gadgets"


def test_scrape_get_filter_keywords_with_list_value():
    metadata = {"searchTerms": ["electronics", "gadgets", "tech"]}
    scrape_request = ScrapeRequestFactory.create(
        enable_bm25_filter=True,
        filter_keywords_path="metaData.searchTerms",
        metadata=metadata
    )
    scrape = Scrape(scrape_request)
    
    keywords = scrape.getFilterKeywords()
    
    assert keywords == "electronics gadgets tech"


def test_scrape_get_filter_keywords_with_nested_path():
    metadata = {"config": {"search": {"terms": "nested keywords"}}}
    scrape_request = ScrapeRequestFactory.create(
        enable_bm25_filter=True,
        filter_keywords_path="metaData.config.search.terms",
        metadata=metadata
    )
    scrape = Scrape(scrape_request)
    
    keywords = scrape.getFilterKeywords()
    
    assert keywords == "nested keywords"


def test_scrape_get_filter_keywords_with_invalid_path():
    metadata = {"searchTerms": "valid"}
    scrape_request = ScrapeRequestFactory.create(
        enable_bm25_filter=True,
        filter_keywords_path="metaData.nonexistent.path",
        metadata=metadata
    )
    scrape = Scrape(scrape_request)
    
    keywords = scrape.getFilterKeywords()
    
    assert keywords == ""


def test_scrape_get_metadata_value_simple_key():
    metadata = {"category": "electronics", "priority": 1}
    scrape_request = ScrapeRequestFactory.create(metadata=metadata)
    scrape = Scrape(scrape_request)
    
    assert scrape.getMetadataValue("category") == "electronics"
    assert scrape.getMetadataValue("priority") == 1


def test_scrape_get_metadata_value_nested_key():
    metadata = {"config": {"timeout": 30, "retries": 3}}
    scrape_request = ScrapeRequestFactory.create(metadata=metadata)
    scrape = Scrape(scrape_request)
    
    assert scrape.getMetadataValue("config.timeout") == 30
    assert scrape.getMetadataValue("config.retries") == 3


def test_scrape_get_metadata_value_invalid_key():
    metadata = {"category": "electronics"}
    scrape_request = ScrapeRequestFactory.create(metadata=metadata)
    scrape = Scrape(scrape_request)
    
    assert scrape.getMetadataValue("nonexistent") is None
    assert scrape.getMetadataValue("category.nonexistent") is None


def test_scrape_store_results_generates_event():
    scrape_request = ScrapeRequestFactory.create()
    scrape = Scrape(scrape_request)
    scrape_results = ScrapeResultsFactory.create()
    
    scrape.storeResults(scrape_results)
    
    assert scrape.scrapeResults == scrape_results
    assert len(scrape.events) == 1
    assert isinstance(scrape.events[0], ScrapeStored)
    assert scrape.events[0].external_job_id == scrape.external_job_id
