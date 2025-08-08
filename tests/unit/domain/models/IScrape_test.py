import pytest
from scrape.domain.models.IScrape import IScrape
from tests.factories.domain_factories import ScrapeRequestFactory, ScrapeResultsFactory


class ConcreteScrape(IScrape):
    pass


def test_iscrape_is_abstract():
    with pytest.raises(TypeError):
        IScrape()


def test_iscrape_initialization():
    scrape_request = ScrapeRequestFactory.create()
    scrape = ConcreteScrape(scrape_request)
    
    assert scrape.external_job_id == scrape_request.external_job_id
    assert scrape.scrapeRequest == scrape_request
    assert scrape.scrapeResults is None
    assert scrape.events == []


def test_iscrape_create_class_method():
    scrape_request = ScrapeRequestFactory.create()
    scrape = ConcreteScrape.create(scrape_request)
    
    assert isinstance(scrape, ConcreteScrape)
    assert scrape.external_job_id == scrape_request.external_job_id
    assert scrape.scrapeRequest == scrape_request


def test_iscrape_store_results():
    scrape_request = ScrapeRequestFactory.create()
    scrape = ConcreteScrape(scrape_request)
    scrape_results = ScrapeResultsFactory.create()
    
    scrape.storeResults(scrape_results)
    
    assert scrape.scrapeResults == scrape_results


def test_iscrape_requires_scrape_request():
    with pytest.raises(TypeError):
        ConcreteScrape()
