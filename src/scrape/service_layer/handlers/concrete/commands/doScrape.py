#lib
from dataclasses import dataclass
from typing import Self

#domain
from scrape.service_layer.handlers.IHandler import IHandler
from scrape.domain.commands.concrete.doScrape import DoScrapeCommand
from scrape.adapters.scrapers.IScraper import IScraper
from scrape.service_layer.units_of_work.IUnitOfWork import IUnitOfWork

@dataclass
class DoScrapeHandler(IHandler):
        async def handle(self, message : DoScrapeCommand, uow: IUnitOfWork, scraper: IScraper):
            with uow:
                scrape = uow.scrapes.get(external_job_id=message.external_job_id)
                if scrape is None:
                    raise Exception("Scrape not found")
                await scrape.doScrape(scraper)
                uow.commit()
                return uow.collect_new_events()