#lib
from dataclasses import dataclass

#domain
from scrape.domain.events.IEvent import IEvent

@dataclass
class ScrapeAdded(IEvent):
    external_job_id: str