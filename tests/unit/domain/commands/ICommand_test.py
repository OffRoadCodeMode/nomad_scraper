import pytest
from dataclasses import dataclass
from scrape.domain.commands.ICommand import ICommand
from scrape.domain.IMessage import IMessage


@dataclass
class ConcreteCommand(ICommand):
    action: str


def test_icommand_inherits_from_imessage():
    assert issubclass(ICommand, IMessage)


def test_icommand_inheritance():
    command = ConcreteCommand(action="test_action")
    assert isinstance(command, ICommand)
    assert isinstance(command, IMessage)
    assert command.action == "test_action"



