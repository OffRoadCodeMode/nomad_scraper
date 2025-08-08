#lib
from typing import List
from datetime import datetime, timezone

#domain
from scrape.domain.objects.urlResult import UrlResult

class ScrapeResults:
    def __init__(self, results : List[UrlResult]):
        self.results = results
        self.timestamp = datetime.now(timezone.utc)
        
    @property
    def successful_scrapes():
        pass
        