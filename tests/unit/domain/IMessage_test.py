import pytest
from dataclasses import dataclass
from scrape.domain.IMessage import IMessage


@dataclass
class ConcreteMessage(IMessage):
    content: str

def test_imessage_inheritance():
    message = ConcreteMessage(content="test")
    assert isinstance(message, IMessage)
    assert message.content == "test"
