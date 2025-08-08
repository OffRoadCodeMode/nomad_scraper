#lib
from fastapi import FastAPI, status
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

#domain
from scrape import bootstrap
from scrape.domain.commands.concrete.addScrape import AddScrapeCommand
from scrape.domain.objects.scrapeRequest import ScrapeRequest

app = FastAPI()
bus = bootstrap.bootstrap()

@app.post("/scrape", status_code=status.HTTP_201_CREATED)
async def scrape(request: ScrapeRequest):
    cmd = AddScrapeCommand(request)
    await bus.handle(cmd)
    return {"message": "Item created", "external_job_id" : request.external_job_id}
