#lib
import abc
from typing import Optional

class IFileSystemRepo(abc.ABC):

    @abc.abstractmethod
    async def store_content(self, content: str, key: str) -> str:
        raise NotImplementedError
    
    @abc.abstractmethod
    async def retrieve_content(self, storage_path: str) -> Optional[str]:
        raise NotImplementedError
    
    @abc.abstractmethod
    async def delete_content(self, storage_path: str) -> bool:
        raise NotImplementedError
    
    @abc.abstractmethod
    def set_session(self):
        raise NotImplementedError
    
    @abc.abstractmethod
    def close_session(self):
        raise NotImplementedError
