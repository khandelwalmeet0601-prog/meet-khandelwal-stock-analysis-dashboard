# Meet-khandelwal-stock-analysis-dashboard
Meet's Stock Analysis Dashboard is a project designed to make stock market information easier to explore and understand through a dashboard-based interface.  It focuses on stock data analysis, market trend visualization, and presenting financial information in an organized format.

A full-stack stock analytics platform built using Streamlit, FastAPI, SQLite, Yahoo Finance, and NumPy for stock analysis, strategy backtesting, and watchlist management.

## Features

- Stock price visualization
- SMA-based trading strategy
- Backtesting engine
- Portfolio performance metrics
- Volatility, return percentage, and max drawdown analysis
- Watchlist management
- Multi-stock comparison
- FastAPI backend
- SQLite database
- Logging and caching

## Tech Stack

- Python
- NumPy
- Pandas
- Streamlit
- FastAPI
- SQLite
- Plotly
- yFinance

## Project Architecture

Streamlit Frontend
|
FastAPI Backend
|
Service Layer
|
SQLite Database / Yahoo Finance

## Installation

```bash
git clone <repo-url>
cd stock_analyser

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt
```

## Run Backend

```bash
uvicorn api.main:app --reload
```

## Run Frontend

```bash
streamlit run app/app.py
```
