import pytest
from scrape.adapters.scrapers.IScraper import IScraper
from tests.factories.infrastructure_factories import InfrastructureFactory
from tests.factories.domain_factories import ScrapeFactory


def test_iscraper_is_abstract():
    with pytest.raises(TypeError):
        IScraper()


def test_iscraper_scrape_property():
    scraper = InfrastructureFactory.create_fake_scraper()
    scrape = ScrapeFactory.create()
    
    scraper.scrape = scrape
    
    assert scraper.scrape == scrape


@pytest.mark.asyncio
async def test_iscraper_doscrape_is_abstract():
    scraper = InfrastructureFactory.create_fake_scraper()
    scrape = ScrapeFactory.create()
    scraper.scrape = scrape
    
    await scraper.doScrape()
    
    assert scraper.scrape_called is True
