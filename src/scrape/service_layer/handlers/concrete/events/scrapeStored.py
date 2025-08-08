#lib
from dataclasses import dataclass

#domain
from scrape.service_layer.handlers.IHandler import IHandler
from scrape.domain.events.concrete.ScrapeStored import ScrapeStored

@dataclass
class ScrapeStoredHandler(IHandler):
        async def handle(self, message : ScrapeStored):
            print(f"Scrape stored for {message.external_job_id}")
            return []