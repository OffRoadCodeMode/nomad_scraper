#lib
import abc
from typing import Self

import logging
logger = logging.getLogger()
logger.setLevel(logging.ERROR)  # or DEBUG, WARNING, ERROR

#domain
from scrape.adapters.repos.IRepo import IRepo

class IUnitOfWork(abc.ABC):
    _scrapes: IRepo

    def __enter__(self) -> Self:
        self.scrapes.set_db_session()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type is not None:
            self._log_exception(exc_type, exc_value, traceback)
            self._rollback()
        self.scrapes.close_db_session()
    
    def _log_exception(self, exc_type, exc_value, traceback):
        logger.exception("Exception in UnitOfWork: %s - %s", exc_type.__name__, str(exc_value))

    def commit(self):
        self._commit()

    def collect_new_events(self):
        if self.scrapes is None:
            raise Exception("Scrapes repository not initialized")
        for scrape in self.scrapes.seen:
            while scrape.events:
                yield scrape.events.pop(0)

    @property
    @abc.abstractmethod
    def scrapes(self) -> IRepo:
        pass

    @scrapes.setter
    @abc.abstractmethod
    def scrapes(self, repo: IRepo) -> None:
        pass

    @abc.abstractmethod
    def _commit(self):
        raise NotImplementedError

    @abc.abstractmethod
    def _rollback(self):
        raise NotImplementedError