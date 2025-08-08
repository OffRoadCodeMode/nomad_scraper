import pytest
from unittest.mock import AsyncMock, Mock
from scrape.service_layer.messagebus import MessageBus
from scrape.domain.commands.concrete.addScrape import AddScrapeCommand
from scrape.domain.events.concrete.ScrapeAdded import ScrapeAdded
from scrape.domain.commands.ICommand import ICommand
from scrape.domain.events.IEvent import IEvent
from scrape.domain.IMessage import IMessage
from tests.factories.domain_factories import CommandFactory, EventFactory
from dataclasses import dataclass


@dataclass
class InvalidMessage(IMessage):
    value: str


class TestMessageBus:
    
    def setup_method(self):
        self.mock_uow = Mock()
        self.mock_command_handler = AsyncMock(return_value=[])
        self.mock_event_handler = AsyncMock(return_value=[])
        
        self.message_bus = MessageBus(
            uow=self.mock_uow,
            command_handlers={AddScrapeCommand: self.mock_command_handler},
            event_handlers={ScrapeAdded: self.mock_event_handler}
        )

    @pytest.mark.asyncio
    async def test_handles_command_successfully(self):
        command = CommandFactory.create_add_scrape()
        
        await self.message_bus.handle(command)
        
        self.mock_command_handler.assert_called_once_with(command)

    @pytest.mark.asyncio
    async def test_handles_event_successfully(self):
        event = EventFactory.create_scrape_added()
        
        await self.message_bus.handle(event)
        
        self.mock_event_handler.assert_called_once_with(event)

    @pytest.mark.asyncio
    async def test_raises_error_for_unregistered_command(self):
        @dataclass
        class UnregisteredCommand(ICommand):
            value: str
        
        command = UnregisteredCommand(value="test")
        
        with pytest.raises(ValueError, match="No handler registered for command 'UnregisteredCommand'"):
            await self.message_bus.handle(command)

    @pytest.mark.asyncio
    async def test_raises_error_for_unregistered_event(self):
        @dataclass
        class UnregisteredEvent(IEvent):
            value: str
        
        event = UnregisteredEvent(value="test")
        
        with pytest.raises(ValueError, match="No handler registered for event 'UnregisteredEvent'"):
            await self.message_bus.handle(event)

    @pytest.mark.asyncio
    async def test_raises_error_for_invalid_message_type(self):
        invalid_message = InvalidMessage(value="test")
        
        with pytest.raises(Exception, match="was not an Event or Command"):
            await self.message_bus.handle(invalid_message)

    @pytest.mark.asyncio
    async def test_processes_messages_returned_by_handlers(self):
        new_event = EventFactory.create_scrape_added()
        self.mock_command_handler.return_value = [new_event]
        
        command = CommandFactory.create_add_scrape()
        
        await self.message_bus.handle(command)
        
        self.mock_command_handler.assert_called_once_with(command)
        self.mock_event_handler.assert_called_once_with(new_event)

    @pytest.mark.asyncio
    async def test_processes_multiple_messages_in_sequence(self):
        event1 = EventFactory.create_scrape_added(external_job_id="job1")
        event2 = EventFactory.create_scrape_added(external_job_id="job2")
        self.mock_command_handler.return_value = [event1, event2]
        
        command = CommandFactory.create_add_scrape()
        
        await self.message_bus.handle(command)
        
        assert self.mock_event_handler.call_count == 2
