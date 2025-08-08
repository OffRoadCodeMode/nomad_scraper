#lib
from dataclasses import dataclass

#domain
from scrape.domain.commands.ICommand import ICommand
from scrape.domain.objects.scrapeRequest import ScrapeRequest

@dataclass
class AddScrapeCommand(ICommand):
    scrapeRequest : ScrapeRequest