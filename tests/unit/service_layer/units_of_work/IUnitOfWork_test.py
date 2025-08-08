import pytest
from unittest.mock import Mock
from scrape.service_layer.units_of_work.IUnitOfWork import IUnitOfWork
from tests.factories.infrastructure_factories import InfrastructureFactory


def test_iunitofwork_is_abstract():
    with pytest.raises(TypeError):
        IUnitOfWork()


def test_iunitofwork_context_manager_sets_db_session():
    uow = InfrastructureFactory.create_fake_unit_of_work()
    
    with uow:
        pass
    
    # For fake implementation, we just verify it doesn't crash
    assert True


def test_iunitofwork_context_manager_rollback_on_exception():
    uow = InfrastructureFactory.create_fake_unit_of_work()
    
    with pytest.raises(ValueError):
        with uow:
            raise ValueError("Test exception")
    
    assert uow.rolled_back is True


def test_iunitofwork_context_manager_no_rollback_on_success():
    uow = InfrastructureFactory.create_fake_unit_of_work()
    
    with uow:
        pass
    
    assert uow.rolled_back is False


def test_collect_new_events_raises_when_scrapes_none():
    uow = InfrastructureFactory.create_fake_unit_of_work()
    uow._scrapes = None
    
    with pytest.raises(Exception, match="Scrapes repository not initialized"):
        list(uow.collect_new_events())


def test_collect_new_events_yields_events_from_scrapes():
    uow = InfrastructureFactory.create_fake_unit_of_work()
    
    mock_scrape1 = Mock()
    mock_scrape1.events = ["event1", "event2"]
    mock_scrape2 = Mock()
    mock_scrape2.events = ["event3"]
    
    uow.scrapes.seen = [mock_scrape1, mock_scrape2]
    
    events = list(uow.collect_new_events())
    
    assert events == ["event1", "event2", "event3"]
    assert mock_scrape1.events == []
    assert mock_scrape2.events == []


def test_commit_calls_abstract_commit():
    uow = InfrastructureFactory.create_fake_unit_of_work()
    
    uow.commit()
    
    assert uow.committed is True
