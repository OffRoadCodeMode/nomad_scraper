import pytest
from dataclasses import dataclass
from scrape.domain.events.IEvent import IEvent


@dataclass
class ConcreteEvent(IEvent):
    event_type: str


def test_ievent_inheritance():
    event = ConcreteEvent(event_type="test_event")
    assert isinstance(event, IEvent)
    assert event.event_type == "test_event"
