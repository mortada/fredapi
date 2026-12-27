import unittest
from urllib.parse import parse_qs, urlsplit
from unittest.mock import patch
from xml.etree.ElementTree import Element, SubElement

from fredapi import Fred


class TestSearchPagination(unittest.TestCase):
    def test_search_only_requests_pages_needed_for_available_results(self):
        cases = [
            (0, 4, [0, 2], 4),  # All results, exact page boundary.
            (4, 9, [0, 2], 4),  # Explicit limit, exact page boundary.
            (8, 3, [0, 2], 3),  # Request larger than the number available.
            (3, 9, [0, 2], 3),  # Partial final page still requires a fetch.
        ]
        for limit, available, expected_offsets, expected_rows in cases:
            with self.subTest(limit=limit, available=available):
                client = Fred(api_key="test")
                client.max_results_per_request = 2
                offsets = []

                def fetch(url, offsets=offsets, available=available):
                    params = parse_qs(urlsplit(url).query)
                    offset = int(params.get("offset", ["0"])[0])
                    offsets.append(offset)

                    root = Element("seriess", count=str(available))
                    for number in range(offset, min(offset + 2, available)):
                        SubElement(root, "series", id=f"SERIES{number}")
                    return root

                with patch.object(
                    client, "_Fred__fetch_data", side_effect=fetch
                ):
                    actual = client.search("employment", limit=limit)

                self.assertEqual(
                    list(actual.index),
                    [f"SERIES{number}" for number in range(expected_rows)],
                )
                self.assertEqual(offsets, expected_offsets)
