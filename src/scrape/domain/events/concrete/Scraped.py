#lib
from dataclasses import dataclass

#domain
from scrape.domain.events.IEvent import IEvent
from scrape.domain.objects.scrapeResults import ScrapeResults

@dataclass
class Scraped(IEvent):
    external_job_id: str
    scrapeResults : ScrapeResults