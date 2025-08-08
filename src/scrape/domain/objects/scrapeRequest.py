#lib
from typing import Set, Dict, Any
from pydantic import BaseModel, ConfigDict
from dataclasses import asdict

#domain
from scrape.domain.objects.url import Url
from scrape.domain.objects.sortKey import SortKey

class ScrapeRequest(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    external_job_id: str
    batchNumber: int
    sortKey: SortKey
    enableBM25Filter: bool
    filterKeywordsPath: str
    urls: Set[Url]
    metaData: Dict[str, Any]

    def to_serializable_dict(self):
        data = self.model_dump(exclude={'urls', 'sortKey'})
        data['urls'] = [asdict(url) for url in self.urls]
        data['sortKey'] = asdict(self.sortKey)
        return data