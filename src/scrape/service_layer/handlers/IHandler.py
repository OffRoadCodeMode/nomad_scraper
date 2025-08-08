#lib
import abc
from dataclasses import dataclass
from typing import List, Self

#domain
from scrape.domain.IMessage import IMessage

@dataclass
class IHandler(abc.ABC):
    
    @abc.abstractmethod
    def handle(self, message : IMessage, **kwargs) -> Self:
        raise NotImplementedError