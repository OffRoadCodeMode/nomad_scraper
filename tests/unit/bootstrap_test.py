import inspect
from scrape.bootstrap import bootstrap, inject_dependencies 
from scrape.service_layer.messagebus import MessageBus
from scrape.domain.commands.ICommand import ICommand
from scrape.service_layer.handlers.IHandler import IHandler
from scrape.service_layer.units_of_work.IUnitOfWork import IUnitOfWork
from tests.factories.infrastructure_factories import InfrastructureFactory
from dataclasses import dataclass


@dataclass
class FakeCommand(ICommand):
    value: str


class FakeHandler(IHandler):
    def handle(self, cmd: FakeCommand, uow: IUnitOfWork):
        pass        

def test_bootstrap_returns_messagebus():
    uow = InfrastructureFactory.create_fake_unit_of_work()
    bus = bootstrap(uow)
    assert isinstance(bus, MessageBus)
    assert hasattr(bus, "handle")


def test_bootstrap_inject_dependencies():
    uow = InfrastructureFactory.create_fake_unit_of_work()
    deps = {'uow': uow}
    handler = inject_dependencies(FakeHandler, deps)
    handler_sig = inspect.signature(handler)
    param_names = list(handler_sig.parameters.keys())
    assert param_names == ['message']
    closure_function = handler.__closure__
    assert closure_function is not None, "Expected closure to exist"
    deps_dict = next(
        cell.cell_contents for cell in handler.__closure__ if isinstance(cell.cell_contents, dict)
    )
    assert deps_dict.get("uow") is uow, "Expected injected uow to be passed in closure"