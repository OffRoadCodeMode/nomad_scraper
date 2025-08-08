import pytest
from unittest.mock import Mock
from scrape.adapters.repos.IRepo import IRepo
from scrape.domain.events.concrete.ScrapeAdded import ScrapeAdded
from scrape.domain.events.concrete.ScrapeStored import ScrapeStored
from tests.factories.infrastructure_factories import InfrastructureFactory
from tests.factories.domain_factories import ScrapeFactory


def test_irepo_is_abstract():
    with pytest.raises(TypeError):
        IRepo()


def test_irepo_add_calls_abstract_add_and_generates_event():
    repo = InfrastructureFactory.create_fake_repo()
    scrape = ScrapeFactory.create()
    
    repo.add(scrape)
    
    assert scrape in repo.seen
    assert len(scrape.events) == 1
    assert isinstance(scrape.events[0], ScrapeAdded)
    assert scrape.events[0].external_job_id == scrape.external_job_id


def test_irepo_get_calls_abstract_get_and_tracks_seen():
    repo = InfrastructureFactory.create_fake_repo()
    scrape = ScrapeFactory.create()
    
    # Add scrape to storage first
    repo._storage[scrape.external_job_id] = scrape
    
    result = repo.get(scrape.external_job_id)
    
    assert result == scrape
    assert scrape in repo.seen


def test_irepo_get_returns_none_for_missing_scrape():
    repo = InfrastructureFactory.create_fake_repo()
    
    result = repo.get("nonexistent_id")
    
    assert result is None


def test_irepo_update_calls_abstract_update_and_generates_event():
    repo = InfrastructureFactory.create_fake_repo()
    scrape = ScrapeFactory.create()
    
    repo.update(scrape)
    
    assert len(scrape.events) == 1
    assert isinstance(scrape.events[0], ScrapeStored)
    assert scrape.events[0].external_job_id == scrape.external_job_id


def test_irepo_add_handles_exceptions():
    repo = InfrastructureFactory.create_fake_repo()
    scrape = ScrapeFactory.create()
    
    # Mock the _add method to raise an exception
    original_add = repo._add
    repo._add = Mock(side_effect=Exception("Database error"))
    
    with pytest.raises(Exception, match="Database error"):
        repo.add(scrape)
    
    # Restore original method
    repo._add = original_add


def test_irepo_update_handles_exceptions():
    repo = InfrastructureFactory.create_fake_repo()
    scrape = ScrapeFactory.create()
    
    # Mock the _update method to raise an exception
    original_update = repo._update
    repo._update = Mock(side_effect=Exception("Database error"))
    
    with pytest.raises(Exception, match="Database error"):
        repo.update(scrape)
    
    # Restore original method
    repo._update = original_update
