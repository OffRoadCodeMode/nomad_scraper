from typing import Set, Dict, Any, List
from scrape.domain.objects.url import Url
from scrape.domain.objects.sortKey import SortKey
from scrape.domain.objects.scrapeRequest import ScrapeRequest
from scrape.domain.objects.scrapeResults import ScrapeResults
from scrape.domain.objects.urlResult import UrlResult
from scrape.domain.commands.concrete.addScrape import AddScrapeCommand
from scrape.domain.commands.concrete.doScrape import DoScrapeCommand
from scrape.domain.commands.concrete.storeScrapeResult import StoreScrapeResultCommand
from scrape.domain.events.concrete.ScrapeAdded import ScrapeAdded
from scrape.domain.events.concrete.Scraped import Scraped
from scrape.domain.events.concrete.ScrapeStored import ScrapeStored
from scrape.domain.models.scrape import Scrape


class UrlFactory:
    @staticmethod
    def create(url: str = "https://example.com", pdf_url: str = None) -> Url:
        return Url(url=url, pdfUrl=pdf_url)
    
    @staticmethod
    def create_set(urls: List[str] = None) -> Set[Url]:
        if urls is None:
            urls = ["https://example.com", "https://test.com"]
        return {Url(url=url) for url in urls}


class SortKeyFactory:
    @staticmethod
    def create(name: str = "searchType", value: str = "product") -> SortKey:
        return SortKey(name=name, value=value)


class ScrapeRequestFactory:
    @staticmethod
    def create(
        external_job_id: str = "job123",
        batch_number: int = 1,
        sort_key: SortKey = None,
        enable_bm25_filter: bool = True,
        filter_keywords_path: str = "keywords.txt",
        urls: Set[Url] = None,
        metadata: Dict[str, Any] = None
    ) -> ScrapeRequest:
        if sort_key is None:
            sort_key = SortKeyFactory.create()
        if urls is None:
            urls = UrlFactory.create_set()
        if metadata is None:
            metadata = {"category": "test"}
        
        return ScrapeRequest(
            external_job_id=external_job_id,
            batchNumber=batch_number,
            sortKey=sort_key,
            enableBM25Filter=enable_bm25_filter,
            filterKeywordsPath=filter_keywords_path,
            urls=urls,
            metaData=metadata
        )


class UrlResultFactory:
    @staticmethod
    def create_successful(
        url: str = "https://example.com",
        content: str = "scraped content",
        timestamp: str = "2024-01-01T00:00:00Z"
    ) -> UrlResult:
        return UrlResult(
            url=url,
            timestamp=timestamp,
            success=True,
            content=content,
            error=False
        )
    
    @staticmethod
    def create_failed(
        url: str = "https://example.com",
        error_message: str = "Connection timeout",
        timestamp: str = "2024-01-01T00:00:00Z"
    ) -> UrlResult:
        return UrlResult(
            url=url,
            timestamp=timestamp,
            success=False,
            errorMessage=error_message,
            error=True
        )


class ScrapeResultsFactory:
    @staticmethod
    def create(results: List[UrlResult] = None) -> ScrapeResults:
        if results is None:
            results = [UrlResultFactory.create_successful()]
        return ScrapeResults(results=results)
    
    @staticmethod
    def create_with_mixed_results() -> ScrapeResults:
        results = [
            UrlResultFactory.create_successful("https://example.com", "content1"),
            UrlResultFactory.create_failed("https://test.com", "Failed to connect")
        ]
        return ScrapeResults(results=results)


class ScrapeFactory:
    @staticmethod
    def create(scrape_request: ScrapeRequest = None) -> Scrape:
        if scrape_request is None:
            scrape_request = ScrapeRequestFactory.create()
        return Scrape.create(scrape_request)
    
    @staticmethod
    def create_with_results(scrape_results: ScrapeResults = None) -> Scrape:
        scrape = ScrapeFactory.create()
        if scrape_results is None:
            scrape_results = ScrapeResultsFactory.create()
        scrape.storeResults(scrape_results)
        return scrape


class CommandFactory:
    @staticmethod
    def create_add_scrape(scrape_request: ScrapeRequest = None) -> AddScrapeCommand:
        if scrape_request is None:
            scrape_request = ScrapeRequestFactory.create()
        return AddScrapeCommand(scrapeRequest=scrape_request)
    
    @staticmethod
    def create_do_scrape(external_job_id: str = "job123") -> DoScrapeCommand:
        return DoScrapeCommand(external_job_id=external_job_id)
    
    @staticmethod
    def create_store_scrape_result(
        external_job_id: str = "job123",
        scrape_results: ScrapeResults = None
    ) -> StoreScrapeResultCommand:
        if scrape_results is None:
            scrape_results = ScrapeResultsFactory.create()
        return StoreScrapeResultCommand(
            external_job_id=external_job_id,
            scrapeResults=scrape_results
        )


class EventFactory:
    @staticmethod
    def create_scrape_added(external_job_id: str = "job123") -> ScrapeAdded:
        return ScrapeAdded(external_job_id=external_job_id)
    
    @staticmethod
    def create_scraped(
        external_job_id: str = "job123",
        scrape_results: ScrapeResults = None
    ) -> Scraped:
        if scrape_results is None:
            scrape_results = ScrapeResultsFactory.create()
        return Scraped(external_job_id=external_job_id, scrapeResults=scrape_results)
    
    @staticmethod
    def create_scrape_stored(external_job_id: str = "job123") -> ScrapeStored:
        return ScrapeStored(external_job_id=external_job_id)
