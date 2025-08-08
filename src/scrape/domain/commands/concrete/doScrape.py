#lib
from dataclasses import dataclass

#domain
from scrape.domain.commands.ICommand import ICommand

@dataclass
class DoScrapeCommand(ICommand):
    external_job_id : str