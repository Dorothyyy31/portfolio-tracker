"""Portfolio Tracker: CS50P Final Project."""

import argparse
import csv
import re
import sys
from datetime import date

class Position:
    """A holding in one stock: ticker, quantity and average cost."""

    def __init__(self, ticker: str, qty: int, avg_price: float) -> None:
        ...  # Day 6 (8 Dec)

    def buy(self, qty: int, price: float) -> None:
        ...  # Day 6: update qty and the weighted average price

    def sell(self, qty: int, price: float) -> float:
        ...  # Day 6: reduce qty, return realised P&L, refuse to oversell


def main() -> None:
    ...  # Day 10 (12 Dec), then Day 14 (16 Dec) for argparse


def parse_trade(row: dict[str, str]) -> dict:
    """Validate one CSV row (date, side, qty, ticker, price) and convert its types."""
    
    trade_date = row['date'].strip()
    date.fromisoformat(trade_date)
    side = row["side"].strip().upper()
    if side not in {"BUY", "SELL"}:
        raise ValueError(f"Invalid side:{row['side']}")
    ticker = row["ticker"].strip()
    if not re.fullmatch(r"^[A-Z]{1,5}$", ticker):
        raise ValueError(f"Invalid ticker: {row['ticker']}")
    qty = int(row["qty"])
    price = float(row["price"])
    if qty <= 0 or price <= 0:
        raise ValueError(f"Invalid quantity or price: {row['qty']}, {row['price']}")
    return {"date":trade_date,"side": side, "qty": qty, "ticker": ticker, "price": price}


def load_trades(path: str) -> list[dict]:
    """Read trades.csv and return validated trades, sorted by date."""
    with open(path) as file:
        return sorted([parse_trade(row) for row in csv.DictReader(file)],key=lambda trades:trades['date'])
    


def load_prices(path: str) -> dict[str, dict[str, float]]:
    """Read prices.csv into {date: {ticker: close}}."""
    prices = {}
    with open(path,encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            innerdict = {}
            trade_date = row["date"]
            for key,value in row.items():
                if key == "date":
                    date.fromisoformat(trade_date)
                    continue
                else:
                    innerdict.update({key:float(value)})
            prices[trade_date] = innerdict
    return prices


def build_positions(trades: list[dict]) -> tuple[dict[str, Position], float]:
    """Replay the trades: return ({ticker: Position}, realised P&L)."""
    ...  # Day 7 (9 Dec)


def cash_balance(trades: list[dict], start_cash: float) -> float:
    """Starting cash, minus money spent on buys, plus money from sells."""
    ...  # Day 8 (10 Dec)


def holdings_rows(positions: dict[str, Position], prices: dict[str, float]) -> list[list]:
    """One table row per holding: qty, avg cost, price, value, unrealised P&L, weight %."""
    ...  # Day 9 (11 Dec)


def portfolio_values(trades: list[dict], prices: dict[str, dict[str, float]], start_cash: float) -> list[tuple[str, float]]:
    """Total portfolio value (cash + holdings) on every price date."""
    ...  # Day 11 (14 Dec)


def daily_returns(values: list[float]) -> list[float]:
    """Percentage change from each value to the next, rounded to 2 decimals."""
    ...  # Day 12 (15 Dec)


def max_drawdown(values: list[float]) -> float:
    """Biggest percentage fall from a running peak."""
    ...  # Day 12 (15 Dec)


def save_chart(values: list[tuple[str, float]], path: str) -> None:
    """Save a line chart of portfolio value over time."""
    ...  # Day 14 (17 Dec)


if __name__ == "__main__":
    main()