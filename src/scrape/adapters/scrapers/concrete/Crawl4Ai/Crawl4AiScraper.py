#lib
from typing import Dict, List
from dataclasses import asdict, dataclass
import os
from datetime import datetime, timezone

#domain
from scrape.adapters.scrapers.IScraper import IScraper
from scrape.domain.models.scrape import Scrape
from scrape.domain.objects.scrapeResults import ScrapeResults
from scrape.adapters.scrapers.concrete.Crawl4Ai.config.BrowserConfig import BrowserConfig
from scrape.adapters.scrapers.concrete.Crawl4Ai.config.CrawlerConfig import CrawlerConfig
from scrape.adapters.scrapers.concrete.Crawl4Ai.config.CrawlerConfig import MarkdownOptions
from scrape.domain.objects.urlResult import UrlResult

#3rdparty
from crawl4ai import AsyncWebCrawler
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator
from crawl4ai.content_filter_strategy import BM25ContentFilter
from crawl4ai.models import RunManyReturn



class Crawl4AiScraper(IScraper):
    def __init__(self):
        self._browser_config = BrowserConfig.create()
        
    async def doScrape(self):
        urls = self.scrape.getUrls()
        results = await self._process_urls(urls)
        self.scrape.scrapeResults = ScrapeResults(results = results)
    
    #Process URLs for single batch with dynamic BM25 filtering
    async def _process_urls(self, urls: List[str]) -> List[UrlResult]:
        results = []
        async with AsyncWebCrawler(config=self._browser_config) as crawler:
            crawler_config = self._configure_crawler_for_batch()
            batch_results = await crawler.arun_many(
                urls=urls,
                config=crawler_config
            )
            for url_result in batch_results:
                result_data = self._process_url_result(url_result)
                results.append(result_data)
        return results
    
    #Configure crawler for batch with dynamic BM25 filtering
    def _configure_crawler_for_batch(self) -> CrawlerConfig:
        verbose: bool = os.getenv('APP_ENV', 'local').lower() == 'local'
        
        # Check if BM25 filtering is enabled
        if self.scrape.scrapeRequest.enableBM25Filter:
            filter_keywords = self.scrape.getFilterKeywords()
            if filter_keywords:
                bm25_filter = BM25ContentFilter(
                    user_query=filter_keywords,
                    bm25_threshold=1.2
                )
                md_generator = DefaultMarkdownGenerator(
                    options=asdict(MarkdownOptions()),
                    content_filter=bm25_filter
                )
                return CrawlerConfig.create(verbose, md_generator)
        
        # No BM25 filtering - use default markdown generator
        md_generator = DefaultMarkdownGenerator(
            options=asdict(MarkdownOptions())
        )
        return CrawlerConfig.create(verbose, md_generator)
        
    #process url results    
    def _process_url_result(self, result: RunManyReturn) -> UrlResult:
        if hasattr(result, 'success') and result.success:
            return self._process_successful_url_result(result)
        else:
            return self._process_failed_url_result(result)
    
    #process url success    
    def _process_successful_url_result(self, result: RunManyReturn) -> UrlResult:
        markdown = result.markdown.fit_markdown
        return UrlResult(url=result.url,
                         success=True,
                         error=False,
                         timestamp=datetime.now(timezone.utc).isoformat(),
                         content=markdown)
    
    #process url error
    def _process_failed_url_result(self, result: RunManyReturn) -> UrlResult:
        errorMessage = getattr(result, 'error_message', 'Unknown error')
        return UrlResult(url=result.url,
                         success=False,
                         error=True,
                         timestamp=datetime.now(timezone.utc).isoformat(),
                         errorMessage=errorMessage)