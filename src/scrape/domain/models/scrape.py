#lib
from typing import List, Any
from typing import Self

#domain
from scrape.domain.models.IScrape import IScrape
from scrape.adapters.scrapers.IScraper import IScraper
from scrape.domain.events.concrete.Scraped import Scraped
from scrape.domain.events.concrete.ScrapeStored import ScrapeStored
from scrape.domain.objects.scrapeResults import ScrapeResults

class Scrape(IScrape):
    
    # doScrape
    # @param scraper: IScraper
    # @return: Self
    async def doScrape(self, scraper: IScraper) -> Self:
        scraper.scrape = self
        await scraper.doScrape()
        self.events.append(
                Scraped(
                    external_job_id=self.external_job_id,
                    scrapeResults=self.scrapeResults
                )
            )
        return self
        
    #getUrls
    #Get URLs as simple list for batch processing
    def getUrls(self) -> List[str]:
        return [url_obj.url for url_obj in self.scrapeRequest.urls]

    #getFilterKeywords
    #Get filter keywords from dynamic metadata path
    def getFilterKeywords(self) -> str:
        if not self.scrapeRequest.enableBM25Filter:
            return ""
        
        # Parse the filterKeywordsPath (e.g., "metaData.searchTerms")
        path_parts = self.scrapeRequest.filterKeywordsPath.split('.')
        current = self.scrapeRequest.to_serializable_dict()
        
        for part in path_parts:
            if isinstance(current, dict) and part in current:
                current = current[part]
            else:
                return ""
        
        # Handle both string and list of strings
        if isinstance(current, list):
            return " ".join(current)
        return str(current) if current else ""

    #getMetadataValue
    #Get metadata value by key path
    def getMetadataValue(self, key_path: str) -> Any:
        path_parts = key_path.split('.')
        current = self.scrapeRequest.metaData
        
        for part in path_parts:
            if isinstance(current, dict) and part in current:
                current = current[part]
            else:
                return None
        
        return current
    
    def storeResults(self, scrapeResults: ScrapeResults):
        """Store scrape results and generate ScrapeStored event"""
        self.scrapeResults = scrapeResults
        self.events.append(
            ScrapeStored(
                external_job_id=self.external_job_id
            )
        )