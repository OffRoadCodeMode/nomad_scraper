#lib
from dataclasses import dataclass
from typing import Set

#domain
from scrape.domain.enums.batchType import batchType
from scrape.domain.objects.url import Url

@dataclass(frozen=True)
class ScrapeBatch:
    type : batchType
    urls : Set[Url]
