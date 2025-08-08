import pytest

from scrape.domain.events.concrete.ScrapeStored import ScrapeStored
from scrape.domain.events.IEvent import IEvent


def test_scrapestored_inherits_from_ievent():
    event = ScrapeStored(external_job_id="job123")
    assert isinstance(event, IEvent)


def test_scrapestored_stores_external_job_id():
    event = ScrapeStored(external_job_id="job456")
    assert event.external_job_id == "job456"


def test_scrapestored_requires_external_job_id():
    with pytest.raises(TypeError):
        ScrapeStored()
