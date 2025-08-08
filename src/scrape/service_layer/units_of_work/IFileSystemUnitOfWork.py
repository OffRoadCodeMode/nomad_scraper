#lib
import abc
from typing import Self

#domain
from scrape.adapters.repos.IFileSystemRepo import IFileSystemRepo

class IFileSystemUnitOfWork(abc.ABC):
    """Unit of Work interface for file system operations"""
    
    _file_storage: IFileSystemRepo

    def __enter__(self) -> Self:
        self.file_storage.set_session()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type is not None:
            self._rollback()
        self.file_storage.close_session()
    
    def commit(self):
        self._commit()

    @property
    @abc.abstractmethod
    def file_storage(self) -> IFileSystemRepo:
        pass

    @file_storage.setter
    @abc.abstractmethod
    def file_storage(self, repo: IFileSystemRepo) -> None:
        pass

    @abc.abstractmethod
    def _commit(self):
        raise NotImplementedError
    
    @abc.abstractmethod
    def _rollback(self):
        raise NotImplementedError
