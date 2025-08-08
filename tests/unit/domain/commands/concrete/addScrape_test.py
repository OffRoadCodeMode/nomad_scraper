from scrape.domain.commands.concrete.addScrape import AddScrapeCommand
from scrape.domain.commands.ICommand import ICommand
from scrape.domain.objects.scrapeRequest import ScrapeRequest
from scrape.domain.objects.url import Url
from scrape.domain.objects.sortKey import SortKey


def test_addscrapecommand_inherits_from_icommand():
    urls = {Url(url="https://example.com")}
    sort_key = SortKey(name="searchType", value="product")
    scrape_request = ScrapeRequest(
        external_job_id="job123",
        batchNumber=1,
        sortKey=sort_key,
        enableBM25Filter=True,
        filterKeywordsPath="keywords.txt",
        urls=urls,
        metaData={}
    )
    
    command = AddScrapeCommand(scrapeRequest=scrape_request)
    assert isinstance(command, ICommand)


def test_addscrapecommand_stores_scrape_request():
    urls = {Url(url="https://example.com")}
    sort_key = SortKey(name="searchType", value="product")
    scrape_request = ScrapeRequest(
        external_job_id="job123",
        batchNumber=1,
        sortKey=sort_key,
        enableBM25Filter=False,
        filterKeywordsPath="",
        urls=urls,
        metaData={"category": "test"}
    )
    
    command = AddScrapeCommand(scrapeRequest=scrape_request)
    assert command.scrapeRequest == scrape_request
    assert command.scrapeRequest.external_job_id == "job123"
    assert command.scrapeRequest.batchNumber == 1
