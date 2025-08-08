#lib
from dataclasses import dataclass
from typing import Optional

#domain
from scrape.domain.objects.url import Url;

@dataclass(frozen=True)
class UrlResult(Url):
    timestamp: str = ""
    success: bool = False
    content : Optional[str] = None
    storage_path: Optional[str] = None
    errorMessage : Optional[str] = None
    media_count: Optional[bool] = None
    attempts : Optional[int] = 0
    error : bool = False    