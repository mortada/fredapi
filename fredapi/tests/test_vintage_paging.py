from datetime import datetime, timedelta
from io import BytesIO
from urllib.parse import parse_qs, urlparse
from xml.etree.ElementTree import Element, SubElement, tostring

import pytest

from fredapi import Fred


@pytest.mark.parametrize(
    "count, offsets", [(0, [0]), (2, [0]), (3, [0, 2]), (4, [0, 2]), (5, [0, 2, 4])]
)
def test_series_vintage_dates_follows_pagination(monkeypatch, count, offsets):
    dates = [datetime(2020, 1, 1) + timedelta(days=i) for i in range(count)]
    requested = []

    def open_url(url):
        parsed = urlparse(url)
        assert parsed.path == "/fred/series/vintagedates"
        query = parse_qs(parsed.query)
        assert query["series_id"] == ["TEST"]
        offset = int(query.get("offset", [0])[0])
        requested.append(offset)
        root = Element("vintage_dates", count=str(count), limit="2", offset=str(offset))
        for date in dates[offset : offset + 2]:
            SubElement(root, "date").text = date.strftime("%Y-%m-%d")
        return BytesIO(tostring(root))

    monkeypatch.setattr("fredapi.fred.urlopen", open_url)
    assert Fred(api_key="unused").get_series_vintage_dates("TEST") == dates
    assert requested == offsets
