"""Offline tests for the crawler's transport and row handling."""
import importlib.util
import unittest
from pathlib import Path
from types import SimpleNamespace, ModuleType
from unittest.mock import Mock, patch

requests = ModuleType("requests")
requests.get = Mock()
bs4 = ModuleType("bs4")
bs4.BeautifulSoup = Mock()
spec = importlib.util.spec_from_file_location(
    "test_crawler_module", Path(__file__).resolve().parents[1] / "crawling_yes24.py"
)
crawler = importlib.util.module_from_spec(spec)
with patch.dict("sys.modules", {"requests": requests, "bs4": bs4}):
    spec.loader.exec_module(crawler)


def row(links, prices):
    return SimpleNamespace(select=lambda selector: links if selector == "a" else prices)


def link(text, href=None):
    return SimpleNamespace(text=text, attrs={} if href is None else {"href": href})


class CrawlerTests(unittest.TestCase):
    def test_request_timeout_and_status(self):
        response = Mock(text="<html></html>")
        requests.get.return_value = response
        bs4.BeautifulSoup.reset_mock()
        result = crawler.parsing_beautifulsoup("https://example.invalid")
        requests.get.assert_called_with("https://example.invalid", timeout=15)
        response.raise_for_status.assert_called_once()
        bs4.BeautifulSoup.assert_called_once_with(response.text, "html.parser")
        self.assertIs(result, bs4.BeautifulSoup.return_value)

    def test_http_error_does_not_parse(self):
        response = Mock()
        response.raise_for_status.side_effect = RuntimeError("HTTP error")
        requests.get.return_value = response
        bs4.BeautifulSoup.reset_mock()
        with self.assertRaises(RuntimeError):
            crawler.parsing_beautifulsoup("https://example.invalid")
        bs4.BeautifulSoup.assert_not_called()

    def test_multiple_rows_skip_missing_fields_and_escape(self):
        price = SimpleNamespace(text="1 & 2")
        rows = [
            row([], []),
            row([link("Missing"), link("", "/item")], []),
            row([link("Missing"), link("")], [price]),
            row([link("External"), link("", "https://evil.invalid/")], [price]),
            row([link("Malformed"), link("", "https://[invalid")], [price]),
            row([link("Script"), link("", "javascript:alert(1)")], [price]),
            row([link("<book>"), link("", "/item?a=1&b=2")], [price]),
            row([link("Second"), link("", "https://www.yes24.com/item")], [price]),
        ]
        soup = SimpleNamespace(select=lambda selector: rows)
        self.assertEqual(
            crawler.extract_book_data(soup),
            '<a href="https://www.yes24.com/item?a=1&amp;b=2">&lt;book&gt;</a>, 1 &amp; 2<br/>\n'
            '<a href="https://www.yes24.com/item">Second</a>, 1 &amp; 2<br/>\n',
        )


if __name__ == "__main__":
    unittest.main()
