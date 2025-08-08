from scrape.domain.commands.concrete.storeScrapeResult import StoreScrapeResultCommand
from scrape.domain.commands.ICommand import ICommand
from scrape.domain.objects.scrapeResults import ScrapeResults
from scrape.domain.objects.urlResult import UrlResult


def test_storescraperesultcommand_inherits_from_icommand():
    results = [UrlResult(url="https://example.com", success=True)]
    scrape_results = ScrapeResults(results=results)
    command = StoreScrapeResultCommand(
        external_job_id="job123",
        scrapeResults=scrape_results
    )
    assert isinstance(command, ICommand)


def test_storescraperesultcommand_stores_job_id_and_results():
    results = [
        UrlResult(url="https://example.com", success=True, content="content1"),
        UrlResult(url="https://test.com", success=False, errorMessage="Failed")
    ]
    scrape_results = ScrapeResults(results=results)
    command = StoreScrapeResultCommand(
        external_job_id="job456",
        scrapeResults=scrape_results
    )
    
    assert command.external_job_id == "job456"
    assert command.scrapeResults == scrape_results
    assert len(command.scrapeResults.results) == 2


def test_storescraperesultcommand_with_empty_results():
    scrape_results = ScrapeResults(results=[])
    command = StoreScrapeResultCommand(
        external_job_id="job789",
        scrapeResults=scrape_results
    )
    
    assert command.external_job_id == "job789"
    assert len(command.scrapeResults.results) == 0
