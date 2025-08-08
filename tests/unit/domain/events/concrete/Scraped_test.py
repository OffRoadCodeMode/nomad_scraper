from scrape.domain.events.concrete.Scraped import Scraped
from scrape.domain.events.IEvent import IEvent
from scrape.domain.objects.scrapeResults import ScrapeResults
from scrape.domain.objects.urlResult import UrlResult


def test_scraped_inherits_from_ievent():
    results = [UrlResult(url="https://example.com", success=True)]
    scrape_results = ScrapeResults(results=results)
    event = Scraped(external_job_id="job123", scrapeResults=scrape_results)
    assert isinstance(event, IEvent)


def test_scraped_stores_job_id_and_results():
    results = [
        UrlResult(url="https://example.com", success=True, content="content1"),
        UrlResult(url="https://test.com", success=False, errorMessage="Failed")
    ]
    scrape_results = ScrapeResults(results=results)
    event = Scraped(external_job_id="job456", scrapeResults=scrape_results)
    
    assert event.external_job_id == "job456"
    assert event.scrapeResults == scrape_results
    assert len(event.scrapeResults.results) == 2


def test_scraped_with_empty_results():
    scrape_results = ScrapeResults(results=[])
    event = Scraped(external_job_id="job789", scrapeResults=scrape_results)
    
    assert event.external_job_id == "job789"
    assert len(event.scrapeResults.results) == 0
