import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd

SRC_DIR = pathlib.Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC_DIR))

import main  # noqa: E402


class TestMainTickerResolution(unittest.TestCase):
    def test_resolve_tickers_prefers_env_variable(self):
        with patch.dict("os.environ", {"TICKERS": " msft, aapl ,MSFT ", "COMPANIES": "GOOGL"}, clear=False):
            tickers = main.resolve_tickers()

        self.assertEqual(tickers, ["MSFT", "AAPL"])

    def test_resolve_tickers_uses_csv_fallback_when_env_missing(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            csv_path = pathlib.Path(tmp_dir) / "tickers.csv"
            pd.DataFrame({"Symbol": ["GOOGL", "AAPL", "GOOGL", None]}).to_csv(csv_path, index=False)

            with patch.dict("os.environ", {"TICKERS": "", "COMPANIES": "", "TICKERS_CSV": str(csv_path)}, clear=False):
                tickers = main.resolve_tickers()

        self.assertEqual(tickers, ["GOOGL", "AAPL"])


if __name__ == "__main__":
    unittest.main()
