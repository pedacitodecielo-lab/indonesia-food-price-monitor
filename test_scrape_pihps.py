"""Run with: python -m unittest"""
import unittest
from unittest.mock import patch

import requests

import scrape_pihps


def response(body, content_type, status=200):
    r = requests.Response()
    r.status_code, r._content, r.url = status, body, "https://example.test/prices"
    r.headers["Content-Type"] = content_type
    return r


HTML = response(b"<html>maintenance</html>", "text/html")
GOOD = response(b'{"data": [1]}', "application/json")


@patch("scrape_pihps.time.sleep")
class NonJsonResponse(unittest.TestCase):
    def test_retries_then_returns_the_good_response(self, sleep):
        with patch("scrape_pihps.requests.get", side_effect=[HTML, GOOD]):
            self.assertEqual(scrape_pihps.get("u"), {"data": [1]})

    def test_fails_with_url_status_and_content_type(self, sleep):
        with patch("scrape_pihps.requests.get", return_value=HTML) as get:
            with self.assertRaisesRegex(RuntimeError, "https://example.test/prices.*HTTP 200.*text/html"):
                scrape_pihps.get("u")
        self.assertEqual(get.call_count, 4)


if __name__ == "__main__":
    unittest.main()
