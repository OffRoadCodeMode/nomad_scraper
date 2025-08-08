# Domain-Driven Design Architecture with Command/Event Pattern

## Overview

This document provides comprehensive instructions for creating applications using a sophisticated Domain-Driven Design (DDD) architecture that combines:

- **Domain-Driven Design (DDD)** principles with clear domain boundaries
- **Command Query Responsibility Segregation (CQRS)** with command and event patterns
- **Unit of Work** pattern for transaction management
- **Repository** pattern with adapter abstraction
- **Custom Dependency Injection** system
- **Message Bus** with sequential internal queue processing
- **Interface-based abstraction** throughout the codebase

## Core Architectural Principles

### 1. Abstraction-First Design
- Every concrete implementation must have a corresponding interface/abstract base class
- Interfaces are prefixed with `I` (e.g., `IRepository`, `IHandler`, `IScraper`)
- All dependencies are injected through interfaces, never concrete classes
- Adapters provide concrete implementations of abstract interfaces

### 2. Domain-Driven Design
- Domain logic is isolated in the `domain` layer
- Business rules and entities reside in domain models
- Domain events capture important business occurrences
- Commands represent user intentions/requests

### 3. Command/Event Driven Architecture
- All user actions are modeled as **Commands**
- Business events are modeled as **Events**
- Commands and Events inherit from `IMessage` base interface
- Handlers process commands and events, potentially generating new messages

### 4. Message Bus Pattern
- Sequential processing of messages in an internal queue
- Commands and events are processed in order
- Handlers can generate new commands/events that are added to the queue
- Ensures consistent processing flow

### 5. Comments
If developing in python, never use multiline comments. Use single line comments instead.

## Folder Structure

```
src/
└── {domain_name}/
    ├── entrypoints/           # Application entry points (API, CLI, etc.)
    │   └── api.py            # FastAPI/Flask endpoints
    ├── bootstrap.py          # Dependency injection configuration
    ├── config.py            # Application configuration
    ├── domain/              # Domain layer - business logic
    │   ├── IMessage.py      # Base message interface
    │   ├── commands/        # Command definitions
    │   │   ├── ICommand.py  # Command base interface
    │   │   └── concrete/    # Concrete command implementations
    │   ├── events/          # Event definitions
    │   │   ├── IEvent.py    # Event base interface
    │   │   └── concrete/    # Concrete event implementations
    │   ├── models/          # Domain models/entities
    │   │   └── I{Entity}.py # Entity interfaces
    │   ├── objects/         # Value objects and DTOs
    │   └── enums/          # Domain enumerations
    ├── service_layer/       # Application/service layer
    │   ├── messagebus.py    # Message bus implementation
    │   ├── handlers/        # Command and event handlers
    │   │   ├── IHandler.py  # Handler base interface
    │   │   ├── index.py     # Handler registration
    │   │   └── concrete/    # Handler implementations
    │   │       ├── commands/
    │   │       └── events/
    │   └── units_of_work/   # Unit of Work pattern
    │       ├── IUnitOfWork.py
    │       └── concrete/
    └── adapters/            # Infrastructure adapters
        ├── repos/           # Repository implementations
        │   ├── IRepo.py
        │   └── concrete/
        └── {external_service}/ # External service adapters
            ├── I{Service}.py
            └── concrete/
```

## Implementation Guide

### Step 1: Domain Layer Foundation

#### 1.1 Base Message Interface
```python
# domain/IMessage.py
import abc
from dataclasses import dataclass

@dataclass
class IMessage(abc.ABC):
    pass
```

#### 1.2 Command and Event Interfaces
```python
# domain/commands/ICommand.py
import abc
from dataclasses import dataclass
from domain.IMessage import IMessage

@dataclass
class ICommand(IMessage):
    pass

# domain/events/IEvent.py
import abc
from dataclasses import dataclass

@dataclass
class IEvent(abc.ABC):
    pass
```

#### 1.3 Domain Models
```python
# domain/models/I{Entity}.py
import abc
from typing import List

class I{Entity}(abc.ABC):
    def __init__(self, {constructor_params}):
        self.{id_field} = {id_value}
        self.events: List = []  # Domain events
    
    @classmethod
    def create(cls, {params}):
        return cls({params})
```

### Step 2: Service Layer - Handlers

#### 2.1 Handler Interface
```python
# service_layer/handlers/IHandler.py
import abc
from dataclasses import dataclass
from typing import List, Self
from domain.IMessage import IMessage

@dataclass
class IHandler(abc.ABC):
    
    @abc.abstractmethod
    def handle(self, message: IMessage, **kwargs) -> Self:
        raise NotImplementedError
```

#### 2.2 Concrete Handlers
```python
# service_layer/handlers/concrete/commands/{command_name}.py
from dataclasses import dataclass
from typing import List
from service_layer.handlers.IHandler import IHandler
from domain.commands.concrete.{CommandName} import {CommandName}
from service_layer.units_of_work.IUnitOfWork import IUnitOfWork

@dataclass
class {CommandName}Handler(IHandler):
    async def handle(self, message: {CommandName}, uow: IUnitOfWork):
        with uow:
            # Business logic here
            uow.commit()
            return uow.collect_new_events()
```

#### 2.3 Handler Registration
```python
# service_layer/handlers/index.py
from domain.commands.concrete.{Command} import {Command}
from service_layer.handlers.concrete.commands.{handler} import {Handler}

COMMAND_HANDLERS = {
    {Command}: {Handler},
}

EVENT_HANDLERS = {
    {Event}: {EventHandler},
}
```

### Step 3: Message Bus Implementation

```python
# service_layer/messagebus.py
from typing import Dict, Type, Callable
import logging
from service_layer.units_of_work import IUnitOfWork
from domain.commands.ICommand import ICommand
from domain.events.IEvent import IEvent
from domain.IMessage import IMessage

class MessageBus:
    def __init__(self, uow: IUnitOfWork, command_handlers: Dict[Type[ICommand], Callable], event_handlers: Dict[Type[IEvent], Callable]):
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
    
    async def handleCommand(self, command: ICommand):
        handler = self.command_handlers[type(command)]
        new_messages = await handler(command)
        self.queue.extend(new_messages)
    
    async def handleEvent(self, event: IEvent):
        handler = self.event_handlers[type(event)]
        new_messages = await handler(event)
        self.queue.extend(new_messages)
```

### Step 4: Unit of Work Pattern

#### 4.1 Unit of Work Interface
```python
# service_layer/units_of_work/IUnitOfWork.py
import abc
from typing import Self
from adapters.repos.IRepo import IRepo

class IUnitOfWork(abc.ABC):
    _{entity_name}s: IRepo

    def __enter__(self) -> Self:
        self.{entity_name}s.set_db_session()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type is not None:
            self._rollback()
        self.{entity_name}s.close_db_session()
    
    def commit(self):
        self._commit()

    def collect_new_events(self):
        for {entity} in self.{entity_name}s.seen:
            while {entity}.events:
                yield {entity}.events.pop(0)

    @property
    @abc.abstractmethod
    def {entity_name}s(self) -> IRepo:
        pass

    @abc.abstractmethod
    def _commit(self):
        raise NotImplementedError
    
    @abc.abstractmethod
    def _rollback(self):
        raise NotImplementedError
```

### Step 5: Repository Pattern

#### 5.1 Repository Interface
```python
# adapters/repos/IRepo.py
import abc
from typing import Set
from domain.models.{entity} import {Entity}

class IRepo(abc.ABC):
    def __init__(self):
        self.seen: Set = set()

    def add(self, {entity}: {Entity}):
        self._add({entity})
        {entity}.events.append({EntityAdded}({entity}.{id_field}))
        self.seen.add({entity})
    
    def get(self, {id_field}: str) -> {Entity}:
        {entity} = self._get({id_field})
        if {entity}:
            self.seen.add({entity})
            return {entity}
        return None
    
    def update(self, {entity}: {Entity}):
        self._update({entity})
        {entity}.events.append({EntityUpdated}({entity}.{id_field}))
        
    @abc.abstractmethod
    def set_db_session(self):
        raise NotImplementedError
    
    @abc.abstractmethod
    def close_db_session(self):
        raise NotImplementedError

    @abc.abstractmethod
    def _add(self, {entity}: {Entity}):
        raise NotImplementedError

    @abc.abstractmethod
    def _get(self, {id_field}: str) -> {Entity}:
        raise NotImplementedError
    
    @abc.abstractmethod
    def _update(self, {entity}: {Entity}):
        raise NotImplementedError
```

### Step 6: Adapter Pattern for External Services

#### 6.1 Service Interface
```python
# adapters/{service_name}/I{Service}.py
import abc
from dataclasses import dataclass
from domain.models.I{Entity} import I{Entity}

@dataclass
class I{Service}(abc.ABC):
    
    @property
    def {entity}(self) -> I{Entity}:
        return self._{entity}

    @{entity}.setter
    def {entity}(self, {entity}: I{Entity}) -> None:
        self._{entity} = {entity}
    
    @abc.abstractmethod
    async def do{Action}(self):
        raise NotImplementedError
```

### Step 7: Dependency Injection Bootstrap

```python
# bootstrap.py
import inspect
from service_layer.units_of_work.IUnitOfWork import IUnitOfWork
from service_layer.units_of_work.concrete.{concrete_uow} import {ConcreteUoW}
from service_layer.handlers.IHandler import IHandler
from service_layer.handlers.index import COMMAND_HANDLERS, EVENT_HANDLERS
from service_layer.messagebus import MessageBus
from adapters.{service}/I{Service} import I{Service}
from adapters.{service}/concrete.{ConcreteService} import {ConcreteService}

def bootstrap(
        uow: IUnitOfWork = {ConcreteUoW}(),
        {service}: I{Service} = {ConcreteService}()
) -> MessageBus:
    dependencies = {"uow": uow, "{service}": {service}}

    injected_command_handlers = {
        command_type: inject_dependencies(handler, dependencies)
        for command_type, handler in COMMAND_HANDLERS.items()
    }
    injected_event_handlers = {
        event_type: inject_dependencies(handler, dependencies)
        for event_type, handler in EVENT_HANDLERS.items()
    }

    return MessageBus(
        uow=uow,
        command_handlers=injected_command_handlers,
        event_handlers=injected_event_handlers,
    )

def inject_dependencies(handler: IHandler, dependencies: dict):
    handler_instance = handler()
    handler_wanted_dependencies = inspect.signature(handler_instance.handle).parameters
    deps = {
        name: dependency
        for name, dependency in dependencies.items()
        if name in handler_wanted_dependencies
    }
    return lambda message: handler_instance.handle(message=message, **deps)
```

### Step 8: Entry Points

```python
# entrypoints/api.py
from fastapi import FastAPI, status
from dotenv import load_dotenv
import os

load_dotenv()

from {domain_name} import bootstrap
from {domain_name}.domain.commands.concrete.{command} import {Command}
from {domain_name}.domain.objects.{request_object} import {RequestObject}

app = FastAPI()
bus = bootstrap.bootstrap()

@app.post("/{endpoint}", status_code=status.HTTP_201_CREATED)
async def {endpoint_function}(request: {RequestObject}):
    cmd = {Command}(request)
    await bus.handle(cmd)
    return {"message": "Item created", "id": request.{id_field}}
```

## Key Implementation Rules

### 1. Interface Segregation
- Every concrete class must implement an interface
- Interfaces define contracts, not implementation details
- Use dependency injection to provide concrete implementations

### 2. Handler Instantiation
- Handlers must be instantiated before calling their methods
- The bootstrap system handles instantiation automatically
- Use `inject_dependencies()` to wire up handler dependencies

### 3. Unit of Work Context Management
- Always use Unit of Work with context managers (`with uow:`)
- UoW handles transaction boundaries and cleanup
- Call `uow.commit()` to persist changes
- Events are collected via `uow.collect_new_events()`

### 4. Message Flow
- Commands represent user intentions
- Events represent things that have happened
- Handlers can return lists of new messages
- Message bus processes messages sequentially

### 5. Domain Events
- Domain models maintain an `events` list
- Events are added when significant domain actions occur
- Repository operations automatically add appropriate events
- Events drive subsequent processing via event handlers

### 6. Error Handling
- Unit of Work automatically rolls back on exceptions
- Message bus provides detailed error messages for missing handlers
- Repository operations include error handling and logging

### 7. Configuration Management
- Use environment variables for configuration
- Provide concrete implementations as default parameters in bootstrap
- Support different implementations for different environments

## Testing Strategy

### 1. Unit Testing
- Test handlers in isolation with mock dependencies
- Test domain models independently
- Use dependency injection to provide test doubles

### 2. Integration Testing
- Test complete message flows through the bus
- Use in-memory implementations for external dependencies
- Test Unit of Work transaction behavior

### 3. End-to-End Testing
- Test through entry points (API endpoints)
- Use test databases and external service mocks
- Verify complete workflows

## Common Patterns

### 1. Command → Event → Command Chain
```
AddEntityCommand → EntityAdded Event → ProcessEntityCommand
```

### 2. Repository Event Generation
```python
def add(self, entity):
    self._add(entity)
    entity.events.append(EntityAdded(entity.id))
    self.seen.add(entity)
```

### 3. Handler Dependency Injection
```python
async def handle(self, message: Command, uow: IUnitOfWork, service: IService):
    # Dependencies automatically injected based on method signature
```

### 4. Message Bus Queue Processing
```python
while self.queue:
    current_message = self.queue.pop(0)
    # Process message, add new messages to queue
```

This architecture provides a robust, testable, and maintainable foundation for complex business applications while maintaining clear separation of concerns and strong abstraction boundaries.