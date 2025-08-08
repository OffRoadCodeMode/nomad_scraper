#lib
import inspect
import os

#domain
from scrape.service_layer.units_of_work.IUnitOfWork import IUnitOfWork
from scrape.service_layer.units_of_work.concrete.dynamoDBUnitOfWork import DynamoDBUnitOfWork
from scrape.service_layer.units_of_work.IFileSystemUnitOfWork import IFileSystemUnitOfWork
from scrape.service_layer.units_of_work.concrete.S3FileSystemUnitOfWork import S3FileSystemUnitOfWork
from scrape.adapters.repos.concrete.S3FileSystemRepo import S3FileSystemRepo

from scrape.service_layer.handlers.IHandler import IHandler
from scrape.service_layer.handlers.index import COMMAND_HANDLERS, EVENT_HANDLERS
from scrape.service_layer.messagebus import MessageBus
from scrape.adapters.scrapers.IScraper import IScraper
from scrape.adapters.scrapers.concrete.Crawl4Ai.Crawl4AiScraper import Crawl4AiScraper

def bootstrap(
        nosql_uow: IUnitOfWork = DynamoDBUnitOfWork(),
        scraper: IScraper = Crawl4AiScraper()
) -> MessageBus:
    # Create S3 file system dependencies
    s3_repo = S3FileSystemRepo(
        bucket_name=os.getenv('S3_BUCKET_NAME', 'scraper-content'),
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
        region_name=os.getenv('AWS_REGION', 'us-east-1'),
        endpoint_url=os.getenv('S3_ENDPOINT_URL')  # For LocalStack
    )
    fs_uow = S3FileSystemUnitOfWork(s3_repo)
    
    dependencies = {
        "nosql_uow": nosql_uow, 
        "uow": nosql_uow,  # Keep backward compatibility
        "fs_uow": fs_uow,
        "scraper": scraper
    }

    injected_command_handlers = {
        command_type: inject_dependencies(handler, dependencies)
        for command_type, handler in COMMAND_HANDLERS.items()
    }
    injected_event_handlers = {
        event_type: inject_dependencies(handler, dependencies)
        for event_type, handler in EVENT_HANDLERS.items()
    }

    return MessageBus(
        uow=nosql_uow,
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
