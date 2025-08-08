from scrape.domain.enums.batchType import BatchType


def test_batchtype_enum_values():
    assert BatchType.NEWS == "news"
    assert BatchType.GENERIC == "generic"
    assert BatchType.ACADEMIC == "academic"
    assert BatchType.VIDEO == "video"


def test_batchtype_string_inheritance():
    assert isinstance(BatchType.NEWS, str)
    assert isinstance(BatchType.GENERIC, str)


def test_batchtype_from_string():
    assert BatchType("news") == BatchType.NEWS
    assert BatchType("generic") == BatchType.GENERIC
    assert BatchType("academic") == BatchType.ACADEMIC
    assert BatchType("video") == BatchType.VIDEO
