#domain

#commands
from scrape.domain.commands.concrete.doScrape import DoScrapeCommand
from scrape.service_layer.handlers.concrete.commands.doScrape import DoScrapeHandler
from scrape.domain.commands.concrete.addScrape import AddScrapeCommand
from scrape.service_layer.handlers.concrete.commands.addScrape import AddScrapeHandler
from scrape.domain.events.concrete.ScrapeAdded import ScrapeAdded
from scrape.service_layer.handlers.concrete.events.scrapeAdded import ScrapeAddedHandler
from scrape.domain.events.concrete.Scraped import Scraped
from scrape.service_layer.handlers.concrete.events.scraped import ScrapedHandler
from scrape.domain.commands.concrete.storeScrapeResult import StoreScrapeResultCommand
from scrape.service_layer.handlers.concrete.commands.storeScrapeResult import StoreScrapeResultHandler
from scrape.domain.events.concrete.ScrapeStored import ScrapeStored
from scrape.service_layer.handlers.concrete.events.scrapeStored import ScrapeStoredHandler

#events
EVENT_HANDLERS = {
    ScrapeAdded: ScrapeAddedHandler,
    Scraped: ScrapedHandler,
    ScrapeStored: ScrapeStoredHandler,
}

COMMAND_HANDLERS = {
    AddScrapeCommand: AddScrapeHandler,
    DoScrapeCommand: DoScrapeHandler,
    StoreScrapeResultCommand: StoreScrapeResultHandler,
}