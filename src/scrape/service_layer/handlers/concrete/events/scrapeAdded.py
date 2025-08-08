#lib
from dataclasses import dataclass
from typing import Self

#domain
from scrape.service_layer.handlers.IHandler import IHandler
from scrape.domain.events.concrete.ScrapeAdded import ScrapeAdded
from scrape.domain.commands.concrete.doScrape import DoScrapeCommand

@dataclass
class ScrapeAddedHandler(IHandler):
        async def handle(self, message : ScrapeAdded):
            return [DoScrapeCommand(message.external_job_id)]