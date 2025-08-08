#lib
import abc
from typing import Set

#domain
from scrape.domain.models.scrape import Scrape
from scrape.domain.events.concrete.ScrapeAdded import ScrapeAdded
from scrape.domain.events.concrete.ScrapeStored import ScrapeStored

class IRepo(abc.ABC):
    def __init__(self):
        self.seen : Set = set()

    def add(self, scrape: Scrape):
        try:
            self._add(scrape)
            scrape.events.append(ScrapeAdded(scrape.external_job_id))
            self.seen.add(scrape)
        except Exception as e:
            print(f"Error adding scrape {scrape.external_job_id}: {e}")
            raise
    
    def get(self, external_job_id : str) -> Scrape:
        scrape : Scrape = self._get(external_job_id)
        if scrape:
            self.seen.add(scrape)
            return scrape
        return None
    
    def update(self, scrape: Scrape):
        try:
            self._update(scrape)
            scrape.events.append(ScrapeStored(scrape.external_job_id))
        except Exception as e:
            print(f"Error updating scrape {scrape.external_job_id}: {e}")
            raise
        
    @abc.abstractmethod
    def set_db_session(self):
        raise NotImplementedError
    
    @abc.abstractmethod
    def close_db_session(self):
        raise NotImplementedError

    @abc.abstractmethod
    def _add(self, scrape: Scrape):
        raise NotImplementedError

    @abc.abstractmethod
    def _get(self, external_job_id: str) -> Scrape:
        raise NotImplementedError
    
    @abc.abstractmethod
    def _update(self, scrape: Scrape):
        raise NotImplementedError
    
