import yfinance as yf
import pandas as pd
import streamlit as st


@st.cache_data(ttl=3600)
def load_data(ticker, start):
    
    print("Fetching from Yahoo Finance")

    data = yf.download(ticker, start=start)
    data.dropna(inplace=True)
    return data


@st.cache_data(ttl=3600)
def load_multiple_data(tickers, start):
    data = yf.download(tickers, start=start)['Close']
    data.dropna(inplace=True)
    return data