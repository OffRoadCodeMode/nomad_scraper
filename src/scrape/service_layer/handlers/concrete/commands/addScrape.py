#lib
from dataclasses import dataclass
from typing import Self

#domain
from scrape.service_layer.handlers.IHandler import IHandler
from scrape.domain.commands.concrete.addScrape import AddScrapeCommand
from scrape.service_layer.units_of_work.IUnitOfWork import IUnitOfWork
from scrape.domain.models.scrape import Scrape

@dataclass
class AddScrapeHandler(IHandler):
        async def handle(self, message : AddScrapeCommand, uow: IUnitOfWork):
            with uow:
                scrape = uow.scrapes.get(external_job_id=message.scrapeRequest.external_job_id)
                if scrape is None:
                    scrape = Scrape.create(message.scrapeRequest)
                    uow.scrapes.add(scrape)
                uow.commit()
                return uow.collect_new_events()