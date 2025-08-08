#lib
import abc
from typing import List, Self

from scrape.domain.objects.scrapeRequest import ScrapeRequest
from scrape.domain.objects.scrapeResults import ScrapeResults
from scrape.domain.events.concrete.ScrapeAdded import ScrapeAdded
from scrape.domain.events.concrete.ScrapeStored import ScrapeStored

class IScrape(abc.ABC):
    def __init__(self, scrapeRequest : ScrapeRequest):
        self.external_job_id : str = scrapeRequest.external_job_id
        self.scrapeRequest : ScrapeRequest = scrapeRequest
        self.scrapeResults : ScrapeResults = None
        self.events : List = []

    @classmethod
    def create(cls, scrapeRequest: ScrapeRequest) -> Self:
        return cls(scrapeRequest)

    def storeResults(self, scrapeResults: ScrapeResults):
        self.scrapeResults = scrapeResults