from scrape.domain.commands.concrete.doScrape import DoScrapeCommand
from scrape.domain.commands.ICommand import ICommand


def test_doscrapecommand_inherits_from_icommand():
    command = DoScrapeCommand(external_job_id="job123")
    assert isinstance(command, ICommand)


def test_doscrapecommand_requires_external_job_id():
    import pytest
    with pytest.raises(TypeError):
        DoScrapeCommand()


def test_doscrapecommand_stores_external_job_id():
    command = DoScrapeCommand(external_job_id="job456")
    assert command.external_job_id == "job456"
