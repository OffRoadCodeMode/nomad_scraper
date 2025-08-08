from unittest.mock import Mock, AsyncMock
from typing import Set
from scrape.service_layer.units_of_work.IUnitOfWork import IUnitOfWork
from scrape.adapters.repos.IRepo import IRepo
from scrape.adapters.scrapers.IScraper import IScraper
from scrape.domain.models.scrape import Scrape
from scrape.domain.events.concrete.ScrapeAdded import ScrapeAdded
from scrape.domain.events.concrete.ScrapeStored import ScrapeStored


class FakeRepo(IRepo):
    def __init__(self):
        super().__init__()
        self._storage = {}
    
    def _add(self, scrape: Scrape):
        self._storage[scrape.external_job_id] = scrape
    
    def _get(self, external_job_id: str) -> Scrape:
        return self._storage.get(external_job_id)
    
    def _update(self, scrape: Scrape):
        self._storage[scrape.external_job_id] = scrape
    
    def set_db_session(self):
        pass
    
    def close_db_session(self):
        pass


class FakeUnitOfWork(IUnitOfWork):
    def __init__(self, repo: IRepo = None):
        if repo is None:
            repo = FakeRepo()
        self._scrapes = repo
        self.committed = False
        self.rolled_back = False
    
    @property
    def scrapes(self) -> IRepo:
        return self._scrapes
    
    @scrapes.setter
    def scrapes(self, repo: IRepo) -> None:
        self._scrapes = repo
    
    def _commit(self):
        self.committed = True
    
    def _rollback(self):
        self.rolled_back = True


class FakeScraper(IScraper):
    def __init__(self):
        self.scrape = None
        self.scrape_called = False
    
    async def doScrape(self):
        self.scrape_called = True
        # Simulate scraping by returning mock results
        from tests.factories.domain_factories import ScrapeResultsFactory
        if self.scrape:
            results = ScrapeResultsFactory.create()
            self.scrape.storeResults(results)


class InfrastructureFactory:
    @staticmethod
    def create_mock_repo() -> Mock:
        mock_repo = Mock(spec=IRepo)
        mock_repo.seen = set()
        mock_repo.set_db_session = Mock()
        mock_repo.close_db_session = Mock()
        return mock_repo
    
    @staticmethod
    def create_mock_unit_of_work(repo: Mock = None) -> Mock:
        if repo is None:
            repo = InfrastructureFactory.create_mock_repo()
        
        mock_uow = Mock(spec=IUnitOfWork)
        mock_uow._scrapes = repo
        mock_uow.scrapes = repo
        mock_uow.committed = False
        mock_uow.rolled_back = False
        mock_uow._commit = Mock()
        mock_uow._rollback = Mock()
        mock_uow.collect_new_events = Mock(return_value=[])
        return mock_uow
    
    @staticmethod
    def create_fake_repo() -> FakeRepo:
        return FakeRepo()
    
    @staticmethod
    def create_fake_unit_of_work(repo: IRepo = None) -> FakeUnitOfWork:
        return FakeUnitOfWork(repo)
    
    @staticmethod
    def create_fake_scraper() -> FakeScraper:
        return FakeScraper()
    
    @staticmethod
    def create_mock_scraper() -> AsyncMock:
        mock_scraper = AsyncMock(spec=IScraper)
        mock_scraper.doScrape = AsyncMock()
        return mock_scraper
