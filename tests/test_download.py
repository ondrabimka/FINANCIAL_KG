import asyncio
import pathlib
import sys
import types
import unittest
from unittest.mock import patch

import pandas as pd

SRC_DIR = pathlib.Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC_DIR))

if "yfinance" not in sys.modules:
    sys.modules["yfinance"] = types.SimpleNamespace(Ticker=type("Ticker", (), {}))

import download  # noqa: E402


class FakeInvalidTickerHandler:
    def __init__(self, ticker):
        self.ticker = ticker

    def is_valid_ticker(self):
        return False


class TestAsyncDataDownloader(unittest.TestCase):
    def test_get_data_returns_empty_frames_for_invalid_ticker(self):
        downloader = download.AsyncDataDownloader(["INVALID"])

        with patch("download.TickerHandler", FakeInvalidTickerHandler):
            results = asyncio.run(downloader.get_data("INVALID"))

        self.assertEqual(len(results), 6)
        self.assertTrue(all(df.empty for df in results))

    def test_concat_or_empty_returns_empty_dataframe_when_all_inputs_empty(self):
        result = download.AsyncDataDownloader._concat_or_empty([pd.DataFrame(), pd.DataFrame()])
        self.assertTrue(result.empty)

    def test_concat_or_empty_concatenates_only_non_empty_dataframes(self):
        first = pd.DataFrame({"ticker": ["AAPL"]})
        second = pd.DataFrame()
        third = pd.DataFrame({"ticker": ["MSFT"]})

        result = download.AsyncDataDownloader._concat_or_empty([first, second, third])

        self.assertEqual(result["ticker"].tolist(), ["AAPL", "MSFT"])

    def test_get_data_uses_thread_offloading(self):
        downloader = download.AsyncDataDownloader(["AAPL"])
        expected = tuple(pd.DataFrame([{"x": 1}]) for _ in range(6))

        async def fake_to_thread(func, ticker):
            return expected

        with patch("download.asyncio.to_thread", new=fake_to_thread):
            result = asyncio.run(downloader.get_data("AAPL"))

        self.assertEqual(len(result), 6)
        self.assertEqual([df.iloc[0]["x"] for df in result], [1, 1, 1, 1, 1, 1])


if __name__ == "__main__":
    unittest.main()
