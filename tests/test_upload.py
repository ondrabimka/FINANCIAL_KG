import pathlib
import sys
import types
import unittest
from unittest.mock import patch

SRC_DIR = pathlib.Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC_DIR))

if "dotenv" not in sys.modules:
    sys.modules["dotenv"] = types.SimpleNamespace(load_dotenv=lambda: None)

if "gqlalchemy" not in sys.modules:
    sys.modules["gqlalchemy"] = types.SimpleNamespace(Memgraph=type("Memgraph", (), {}))

if "db.models" not in sys.modules:
    dummy_cls = type("Dummy", (), {})
    sys.modules["db.models"] = types.SimpleNamespace(
        About_NT=dummy_cls,
        Created=dummy_cls,
        Holds_IHT=dummy_cls,
        Holds_IT=dummy_cls,
        Holds_MT=dummy_cls,
        InsiderHolder=dummy_cls,
        InsiderTransaction=dummy_cls,
        Institution=dummy_cls,
        Involves=dummy_cls,
        MutualFund=dummy_cls,
        News=dummy_cls,
        Ticker=dummy_cls,
    )

from db.upload import DataUploader  # noqa: E402


class FakeNodeLoadSuccess:
    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.saved = False

    def load(self, _memgraph):
        return self

    def save(self, _memgraph):
        self.saved = True
        return self


class FakeNodeLoadFailCreateSuccess:
    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.saved = False

    def load(self, _memgraph):
        raise RuntimeError("not found")

    def save(self, _memgraph):
        self.saved = True
        return self


class FakeNodeLoadFailCreateFail:
    def __init__(self, **kwargs):
        self.kwargs = kwargs

    def load(self, _memgraph):
        raise RuntimeError("not found")

    def save(self, _memgraph):
        raise RuntimeError("create failed")


class TestDataUploaderHelpers(unittest.TestCase):
    def setUp(self):
        self.uploader = DataUploader.__new__(DataUploader)
        self.uploader.memgraph = object()

    def test_is_missing_handles_none_nan_and_blank_strings(self):
        self.assertTrue(self.uploader._is_missing(None))
        self.assertTrue(self.uploader._is_missing(float("nan")))
        self.assertTrue(self.uploader._is_missing("   "))
        self.assertFalse(self.uploader._is_missing("AAPL"))
        self.assertFalse(self.uploader._is_missing(0))

    def test_load_or_create_returns_none_when_unique_value_missing(self):
        result = self.uploader._load_or_create_unique_node(
            FakeNodeLoadSuccess,
            "ticker",
            {"ticker": "   "},
            "ticker",
        )
        self.assertIsNone(result)

    def test_load_or_create_uses_loaded_node_when_exists(self):
        result = self.uploader._load_or_create_unique_node(
            FakeNodeLoadSuccess,
            "ticker",
            {"ticker": "AAPL", "longName": "Apple"},
            "ticker",
        )
        self.assertIsInstance(result, FakeNodeLoadSuccess)
        self.assertFalse(result.saved)
        self.assertEqual(result.kwargs, {"ticker": "AAPL"})

    def test_load_or_create_creates_node_when_load_fails(self):
        result = self.uploader._load_or_create_unique_node(
            FakeNodeLoadFailCreateSuccess,
            "ticker",
            {"ticker": "MSFT", "longName": "Microsoft"},
            "ticker",
        )
        self.assertIsInstance(result, FakeNodeLoadFailCreateSuccess)
        self.assertTrue(result.saved)
        self.assertEqual(result.kwargs, {"ticker": "MSFT", "longName": "Microsoft"})

    def test_load_or_create_returns_none_when_create_fails(self):
        with patch("db.upload.logger.error") as logger_error:
            result = self.uploader._load_or_create_unique_node(
                FakeNodeLoadFailCreateFail,
                "ticker",
                {"ticker": "GOOGL"},
                "ticker",
            )
        self.assertIsNone(result)
        logger_error.assert_called()


if __name__ == "__main__":
    unittest.main()
