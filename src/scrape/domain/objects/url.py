#lib
from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class Url:
    url: str
    pdfUrl: Optional[str] = None