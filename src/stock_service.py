from src.data_loader import load_data
from src.logger import logger


class StockService:

    def get_stock_data(self, ticker, start_date):

        logger.info(
            f"Fetching stock data for {ticker}"
        )

        return load_data(
            ticker,
            start_date
        )