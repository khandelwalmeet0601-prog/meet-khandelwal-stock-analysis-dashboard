from fastapi import FastAPI

from src.stock_service import StockService
from src.watchlist_service import (
    add_to_watchlist,
    get_watchlist,
    remove_from_watchlist
)

app = FastAPI(
    title="Stock Analysis API",
    version="1.0.0"
)

service = StockService()


@app.get("/")
def home():
    return {
        "message": "Stock Analysis API Running"
    }


@app.get("/stock/{ticker}")
def get_stock(ticker: str):

    data = service.get_stock_data(
        ticker,
        "2022-01-01"
    )

    # Flatten MultiIndex columns
    if hasattr(data.columns, "levels"):
        data.columns = data.columns.get_level_values(0)

    data = data.reset_index()

    # Convert dates to string
    data["Date"] = data["Date"].astype(str)

    return data.to_dict(
        orient="records"
    )

@app.get("/watchlist")
def fetch_watchlist():

    stocks = get_watchlist()

    return {
        "watchlist": stocks
    }


@app.post("/watchlist/{ticker}")
def add_stock(ticker: str):

    add_to_watchlist(ticker)

    return {
        "message": f"{ticker} added to watchlist"
    }


@app.delete("/watchlist/{ticker}")
def delete_stock(ticker: str):

    remove_from_watchlist(ticker)

    return {
        "message": f"{ticker} removed from watchlist"
    }
