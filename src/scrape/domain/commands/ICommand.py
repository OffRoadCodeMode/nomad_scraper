#lib
import abc
from dataclasses import dataclass

#domain
from scrape.domain.IMessage import IMessage

@dataclass
class ICommand(IMessage):
    pass