#lib
from dataclasses import dataclass

#domain
from scrape.domain.events.IEvent import IEvent

@dataclass
class ScrapeStored(IEvent):
    external_job_id: str