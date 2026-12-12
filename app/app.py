import streamlit as st
import sys
import os
import pandas as pd
import plotly.graph_objects as go

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.database import create_tables
from src.logger import logger

from src.api_client import (
    add_to_watchlist,
    get_watchlist,
    remove_from_watchlist
)
from datetime import datetime

from src.data_loader import load_multiple_data
from src.indicators import add_sma
from src.strategy import generate_signals
from src.backtest import backtest
from src.utils import calculate_metrics, compute_returns, compute_volatility, max_drawdown
from src.api_client import get_stock_data, add_to_watchlist,get_watchlist,remove_from_watchlist

from src.config import *
if "selected_ticker" not in st.session_state:
    st.session_state["selected_ticker"] = DEFAULT_TICKER

create_tables()

#Page Config
st.set_page_config(layout="wide")
st.title("Trading Dashboard")
st.caption("Backtesting + Strategy Analysis + Multi-Stock Comparison")


# Sidebar
st.sidebar.header("Controls")

from src.config import *

ticker = st.sidebar.text_input(
    "Stock",
    value=st.session_state["selected_ticker"]
)
st.session_state["selected_ticker"] = ticker

if st.sidebar.button("Add To Watchlist"):
    add_to_watchlist(ticker)
    st.sidebar.success(f"{ticker} added!")

st.sidebar.markdown("---")
st.sidebar.subheader("Watchlist")

saved_stocks = get_watchlist()

for stock in saved_stocks:

    col1, col2 = st.sidebar.columns([4, 1])

    if col1.button(
        stock,
        key=f"select_{stock}"
    ):
        st.session_state["selected_ticker"] = stock
        st.rerun()

    if col2.button(
        "x",
        key=f"delete_{stock}"
    ):
        remove_from_watchlist(stock)
        st.rerun()

start_date = st.sidebar.date_input(
    "Start Date",
    pd.to_datetime("2022-01-01")
)
st.sidebar.subheader("Strategy Settings")
short_window = st.sidebar.slider(
    "Short SMA",
    MIN_SHORT_SMA,
    MAX_SHORT_SMA,
    DEFAULT_SHORT_SMA
)

long_window = st.sidebar.slider(
    "Long SMA",
    MIN_LONG_SMA,
    MAX_LONG_SMA,
    DEFAULT_LONG_SMA
)

st.sidebar.subheader("Comparison")
show_compare = st.sidebar.checkbox("Enable Multi-Stock Comparison")

tickers = []
if show_compare:
    tickers = st.sidebar.multiselect(
        "Select Stocks (max 3)",
        ["TCS.NS", "RELIANCE.NS", "INFY.NS", "HDFCBANK.NS", "^NSEI"],
        default=["TCS.NS", "INFY.NS"]
    )

    if len(tickers) > 3:
        st.warning("Select max 3 stocks")
        st.stop()


# Data validation
min_days = long_window * 3
if (datetime.today().date() - start_date).days < min_days:
    st.warning("Not enough data. Select an earlier start date.")
    st.stop()


# Load data
with st.spinner("Fetching stock data..."):
    try:

        data = get_stock_data(ticker)

        if data.empty:
            st.error("No data found for this ticker.")
            st.stop()

    except Exception as e:

        logger.error(str(e))

        st.error(
            "Unable to fetch stock data."
        )

        st.stop()


# FIX: Flatten MultiIndex columns (CRITICAL)
if isinstance(data.columns, pd.MultiIndex):
    data.columns = data.columns.get_level_values(0)

# FIX: Remove duplicate columns
data = data.loc[:, ~data.columns.duplicated()]


# Strategy
data = add_sma(data, short_window, long_window)
data.dropna(inplace=True)

# Generate buy/sell signals
data = generate_signals(data)

# Debug info
st.sidebar.markdown("---")
st.sidebar.metric(
    "Buy Signals",
    int((data['Signal'] == 1).sum())
)

st.sidebar.metric(
    "Sell Signals",
    int((data['Signal'] == -1).sum())
)
# Run backtest
data = backtest(data)
data = compute_returns(data)

volatility = compute_volatility(data)
mdd = max_drawdown(data['Portfolio'])
final_value, return_pct, trades = calculate_metrics(data)


# metrics
st.markdown("Key Metrics")

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Final Value", f"₹{final_value:,.2f}")
col2.metric("Return %", f"{return_pct:.2f}%")
col3.metric("Trades", int(trades))
col4.metric("Volatility", f"{volatility:.2f}")        #Volatility is the statistical measure of price fluctuations
col5.metric("Max Drawdown", f"{mdd*100:.2f}%")


# Multi-Stock Comparison
if show_compare and len(tickers) > 0:

    st.markdown("---")
    st.markdown("Multi-Stock Comparison")

    multi_data = load_multiple_data(tickers, start_date)

    # Normalize
    normalized = multi_data / multi_data.iloc[0] * 100

    fig_multi = go.Figure()

    for col in normalized.columns:
        fig_multi.add_trace(go.Scatter(
            x=normalized.index,
            y=normalized[col],
            name=str(col)
        ))

    st.plotly_chart(fig_multi, use_container_width=True)

# Strategy Analysis
st.markdown("---")
st.markdown("Strategy Analysis")

#CLEAN DATA FOR PLOTTING
plot_data = data[['Close', 'SMA_Short', 'SMA_Long', 'Signal']].copy()
plot_data.dropna(inplace=True)

#ENSURE NUMERIC TYPES
plot_data['Close'] = plot_data['Close'].astype(float)
plot_data['SMA_Short'] = plot_data['SMA_Short'].astype(float)
plot_data['SMA_Long'] = plot_data['SMA_Long'].astype(float)

#Plotting

fig = go.Figure()

# Price
fig.add_trace(go.Scatter(
    x=plot_data.index,
    y=plot_data['Close'],
    mode='lines',
    name='Price'
))

# SMA Short
fig.add_trace(go.Scatter(
    x=plot_data.index,
    y=plot_data['SMA_Short'],
    mode='lines',
    name='SMA Short'
))

# SMA Long
fig.add_trace(go.Scatter(
    x=plot_data.index,
    y=plot_data['SMA_Long'],
    mode='lines',
    name='SMA Long'
))

# Buy signals
buy = plot_data[plot_data['Signal'] == 1]
fig.add_trace(go.Scatter(
    x=buy.index,
    y=buy['Close'],
    mode='markers',
    marker=dict(symbol='triangle-up', size=10),
    name='Buy'
))

# Sell signals
sell = plot_data[plot_data['Signal'] == -1]
fig.add_trace(go.Scatter(
    x=sell.index,
    y=sell['Close'],
    mode='markers',
    marker=dict(symbol='triangle-down', size=10),
    name='Sell'
))

st.plotly_chart(fig, use_container_width=True)


#Portfolio Performance

st.markdown("---")
st.markdown("Portfolio Performance")

fig2 = go.Figure()
fig2.add_trace(go.Scatter(
    x=data.index,
    y=data['Portfolio'],
    name="Portfolio"
))

st.plotly_chart(fig2, use_container_width=True)
