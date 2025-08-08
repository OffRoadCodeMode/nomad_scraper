#lib
import abc
from dataclasses import dataclass
import abc

#domain
from scrape.domain.models.IScrape import IScrape

@dataclass
class IScraper(abc.ABC):
    
    @property
    def scrape(self) -> IScrape:
        return self._scrape

    @scrape.setter
    def scrape(self, scrape: IScrape) -> None:
        self._scrape = scrape
    
    @abc.abstractmethod
    async def doScrape(self):
        raise NotImplementedError