#lib
from dataclasses import dataclass

#domain
from scrape.domain.commands.ICommand import ICommand
from scrape.domain.objects.scrapeResults import ScrapeResults

@dataclass
class StoreScrapeResultCommand(ICommand):
    external_job_id : str
    scrapeResults : ScrapeResults