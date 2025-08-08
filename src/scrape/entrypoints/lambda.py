# lib
import json
import asyncio
from typing import Dict, Any
from dotenv import load_dotenv
import os
load_dotenv()

# domain
from scrape import bootstrap
from scrape.domain.commands.concrete.addScrape import AddScrapeCommand
from scrape.domain.objects.scrapeRequest import ScrapeRequest

def lambda_handler(event: Dict[str, Any], context) -> Dict[str, Any]:
    try:
        request_data = parse_event_body(event)
        scrape_request = create_scrape_request(request_data)
        execute_scrape_command(scrape_request)
        return create_success_response(scrape_request.external_job_id)
        
    except json.JSONDecodeError as e:
        return create_error_response(400, "Invalid JSON in request body", str(e))
    except ValueError as e:
        return create_error_response(400, "Invalid request data", str(e))
    except Exception as e:
        return create_error_response(500, "Internal server error", str(e))


def parse_event_body(event: Dict[str, Any]) -> Dict[str, Any]:
    if "body" in event:
        # API Gateway format - body is always a JSON string
        return json.loads(event["body"])
    else:
        # Direct invocation format
        return event


def create_scrape_request(request_data: Dict[str, Any]) -> ScrapeRequest:
    return ScrapeRequest(**request_data)


def execute_scrape_command(scrape_request: ScrapeRequest) -> None:
    cmd = AddScrapeCommand(scrape_request)
    message_bus = bootstrap.bootstrap()
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(message_bus.handle(cmd))
    finally:
        loop.close()


def create_success_response(external_job_id: str) -> Dict[str, Any]:
    return {
        "statusCode": 201,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type",
            "Access-Control-Allow-Methods": "POST, OPTIONS",
        },
        "body": json.dumps({
            "message": "Item created",
            "external_job_id": external_job_id,
        }),
    }


def create_error_response(status_code: int, error: str, details: str) -> Dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({
            "error": error,
            "details": details
        }),
    }
