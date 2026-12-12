import requests
import pandas as pd
import requests

BASE_URL = "http://127.0.0.1:8000"


def get_watchlist():

    response = requests.get(
        f"{BASE_URL}/watchlist"
    )

    return response.json()["watchlist"]


def add_to_watchlist(ticker):

    requests.post(
        f"{BASE_URL}/watchlist/{ticker}"
    )


def remove_from_watchlist(ticker):

    requests.delete(
        f"{BASE_URL}/watchlist/{ticker}"
    )

def get_stock_data(ticker):

    response = requests.get(
        f"{BASE_URL}/stock/{ticker}"
    )

    data = response.json()

    return pd.DataFrame(data)