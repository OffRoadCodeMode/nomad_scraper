import pytest
from scrape.domain.events.concrete.ScrapeAdded import ScrapeAdded
from scrape.domain.events.IEvent import IEvent

def test_scrapeadded_inherits_from_ievent():
    event = ScrapeAdded(external_job_id="job123")
    assert isinstance(event, IEvent)


def test_scrapeadded_stores_external_job_id():
    event = ScrapeAdded(external_job_id="job456")
    assert event.external_job_id == "job456"


def test_scrapeadded_requires_external_job_id():
    with pytest.raises(TypeError):
        ScrapeAdded()
