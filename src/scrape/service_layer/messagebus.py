#lib
from typing import Dict, Type, Callable
import logging

#domain
from scrape.service_layer.units_of_work import IUnitOfWork
from scrape.domain.commands.ICommand import ICommand
from scrape.domain.events.IEvent import IEvent
from scrape.domain.IMessage import IMessage

logger = logging.getLogger(__name__)

class MessageBus:
    def __init__(
        self,
        uow : IUnitOfWork,
        command_handlers: Dict[Type[ICommand], Callable],
        event_handlers: Dict[Type[IEvent], Callable]
    ):
        self.uow = uow
        self.command_handlers = command_handlers
        self.event_handlers = event_handlers

    async def handle(self, message: IMessage):
        self.queue = [message]
        while self.queue:
            current_message = self.queue.pop(0)
            if isinstance(current_message, ICommand):
                await self.handleCommand(current_message)
            elif isinstance(current_message, IEvent):
                await self.handleEvent(current_message)
            else:
                 raise Exception(f"{current_message} was not an Event or Command")
            
    async def handleCommand(self, command : ICommand):
        try:
            if type(command) not in self.command_handlers:
                available_commands = list(self.command_handlers.keys())
                raise ValueError(
                    f"No handler registered for command '{type(command).__name__}'. "
                    f"Available command handlers: {[cmd.__name__ for cmd in available_commands]}. "
                    f"Please register a handler in the COMMAND_HANDLERS dictionary in handlers/index.py"
                )
            
            handler = self.command_handlers[type(command)]
            new_messages = await handler(command)
            self.queue.extend(new_messages)
        except Exception:
            logger.exception("Exception handling command %s", command)
            raise   

    async def handleEvent(self, event : IEvent):
        try:
            if type(event) not in self.event_handlers:
                available_events = list(self.event_handlers.keys())
                raise ValueError(
                    f"No handler registered for event '{type(event).__name__}'. "
                    f"Available event handlers: {[evt.__name__ for evt in available_events]}. "
                    f"Please register a handler in the EVENT_HANDLERS dictionary in handlers/index.py"
                )
            
            handler = self.event_handlers[type(event)]
            new_messages = await handler(event)
            self.queue.extend(new_messages)
        except Exception:
            logger.exception("Exception handling event %s", event)
            raise
