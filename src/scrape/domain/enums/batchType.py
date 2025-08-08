from enum import Enum

class BatchType(str, Enum):
    NEWS = "news"
    GENERIC = "generic"
    ACADEMIC = "academic"
    VIDEO = "video"