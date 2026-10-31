import asyncio
import os

import pandas as pd

from utils import DATA_DIR, setup_custom_logger

logger = setup_custom_logger(__name__)


def resolve_tickers():
    env_tickers = os.getenv("TICKERS") or os.getenv("COMPANIES")
    if env_tickers:
        tickers = [ticker.strip().upper() for ticker in env_tickers.split(",") if ticker.strip()]
        logger.info(f"Loaded {len(tickers)} tickers from environment variable")
        return list(dict.fromkeys(tickers))

    ticker_csv = os.getenv("TICKERS_CSV", str(DATA_DIR / "nasdaq_screener_1721725526813.csv"))
    ticker_csv_path = DATA_DIR.parent / ticker_csv if not os.path.isabs(ticker_csv) else ticker_csv
    tickers_df = pd.read_csv(ticker_csv_path).dropna(subset=["Symbol"])
    tickers = [ticker.strip().upper() for ticker in tickers_df["Symbol"].astype(str).tolist() if ticker.strip()]
    logger.info(f"Loaded {len(tickers)} tickers from CSV source: {ticker_csv_path}")
    return list(dict.fromkeys(tickers))


def run():
    from db.upload import DataUploader
    from download import AsyncDataDownloader

    logger.info("Program started")
    logger.info("----------------")

    tickers = resolve_tickers()
    logger.info("Getting data for the following tickers:")
    logger.info(tickers)

    downloader = AsyncDataDownloader(tickers)
    asyncio.run(downloader.download_data_by_chunks())
    logger.info("All data downloaded")
    logger.info("Uploading data to the database")

    uploader = DataUploader()
    uploader.reupload_all_data()
    logger.info("All data uploaded")
    logger.info("Program finished")


if __name__ == "__main__":
    run()
