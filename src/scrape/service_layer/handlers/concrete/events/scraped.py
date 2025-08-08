#lib
from dataclasses import dataclass

#domain
from scrape.service_layer.handlers.IHandler import IHandler
from scrape.domain.events.concrete.Scraped import Scraped
from scrape.service_layer.units_of_work.IUnitOfWork import IUnitOfWork
from scrape.domain.commands.concrete.storeScrapeResult import StoreScrapeResultCommand

@dataclass
class ScrapedHandler(IHandler):
        async def handle(self, message : Scraped, uow: IUnitOfWork):
            return [StoreScrapeResultCommand(message.external_job_id, message.scrapeResults)]