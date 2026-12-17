"""Portfolio Tracker: CS50P Final Project."""

import argparse
import csv
import re
import sys
from datetime import date
from tabulate import tabulate
START_CASH = 50_000

class Position:
    """A holding in one stock: ticker, quantity and average cost."""
    def __init__(self, ticker, qty, avg_price):
        self.ticker = ticker
        self.qty = qty
        self.avg_price = avg_price
  

    def __str__(self):
        return f"{self.ticker}: {self.qty} @ {self.avg_price:.2f}"

    # ---------- ticker ----------
    @property
    def ticker(self):
        return self._ticker

    @ticker.setter
    def ticker(self, ticker):
        pattern = r"[A-Z]{1,5}"
        if not re.fullmatch(pattern,ticker):
            raise ValueError("Invalid Ticker")
        self._ticker=ticker


    # ---------- qty ----------
    @property
    def qty(self):
        return self._qty


    @qty.setter
    def qty(self, qty):
        if not isinstance(qty, int) or qty < 0:
            raise ValueError("Invalid quantity")
        self._qty = qty


    # ---------- avg_price ----------
    @property
    def avg_price(self):
        return self._avg_price


    @avg_price.setter
    def avg_price(self, price):

        if price <= 0:
            raise ValueError("Invalid price")
        self._avg_price = price
    

    def buy(self, qty: int, price: float) -> None:       
        if qty <=0 or price<=0:
            raise ValueError("Invalid quantity or price")
        else:
            total_qty=self._qty+qty
            weighted_avg_price = (self._qty * self._avg_price + qty * price) / total_qty
            self.qty=total_qty
            self.avg_price=weighted_avg_price
            
    def sell(self, qty: int, price: float) -> float:
        if qty <=0 or price<=0:
            raise ValueError("Invalid quantity or price")
        elif qty > self.qty:
            raise ValueError(f"Cannot sell {qty} {self.ticker}: only {self.qty} held")
        else:
            profit = (price-self.avg_price)*qty
            self.qty=self.qty-qty
        return profit



def main() -> None:
    parser = argparse.ArgumentParser(description="Portfolio tracker")
    parser.add_argument("trades", help="CSV of trades")
    parser.add_argument("prices", help="CSV of daily closing prices")
    parser.add_argument("--cash", type=float, default=START_CASH, help="starting cash")
    parser.add_argument("--chart", help="save a value chart to this PNG file")
    args = parser.parse_args()
    if args.cash<=0:                                    # Q4: reject a bad --cash
        parser.error("The starting cash must be positive")

    try:
        trades = load_trades(args.trades)
        prices = load_prices(args.prices)
        positions, realised = build_positions(trades)
        latest = max(d for d in prices)                       
        rows = holdings_rows(positions, prices[latest])
        cash = cash_balance(trades, args.cash)                                     
        pairs = portfolio_values(trades, prices, args.cash)
        values = [v for _, v in pairs]
        total_return = values[-1]/args.cash-1
        drawdown = max_drawdown(values)
    except (FileNotFoundError, ValueError, KeyError) as e:
        sys.exit(e)
  
                                           
    print(f"Holdings on {latest}")
    print(tabulate(rows, headers=["Ticker","Qty","Avg Cost","Price","Value","Unrealised P&L","Weight %"], floatfmt=".2f"))
    print(f"Cash: {cash:,.2f}")
    print(f"Realised P&L: {realised:,.2f}")
    print(f"Total return: {total_return:.2%}")
    print(f"Max drawdown: {drawdown:.2%}")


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
    positions = {}
    realisedPL = 0
    for trade in trades:
        if trade["ticker"] not in positions:
            positions[trade["ticker"]]=Position(trade["ticker"],0,trade["price"])
        if trade["side"] == 'BUY':
            positions[trade["ticker"]].buy(trade["qty"],trade["price"])
        else:
            realisedPL += positions[trade["ticker"]].sell(trade['qty'],trade['price'])
    return positions,realisedPL


def cash_balance(trades: list[dict], start_cash: float) -> float:
    cash = start_cash
    for trade in trades:
        amount = trade["qty"]*trade["price"]
        if trade["side"] == "BUY":
            cash -= amount
            if cash < 0:
                raise ValueError(f"Not enough cash on {trade['date']} to buy {trade['qty']} {trade['ticker']}")
        else:
            cash += amount
    return round(cash,2)


def holdings_rows(positions: dict[str, Position], prices: dict[str, float]) -> list[list]:
    total = 0
    
    for ticker, position in positions.items():
        if position.qty == 0:
            continue
        elif ticker not in prices:
            raise KeyError(f"The ticker {ticker} is not exist")
        else:
            price = prices[ticker]
            total += price*position.qty
    rows = []
    for ticker,position in positions.items():
        if position.qty == 0:
            continue
        else:
            price = prices[ticker]
            value = position.qty*price
            pnl = (price-position.avg_price)*position.qty
            weight = value/(total)*100
            rows.append([ticker,position.qty,round(position.avg_price,2),price,round(value,2),round(pnl,2),round(weight,2)])

    return rows


def portfolio_values(trades: list[dict], prices: dict[str, dict[str, float]], start_cash: float) -> list[tuple[str, float]]:
    values = []
    for d in sorted(prices):                                  
        so_far = [t for t in trades if t["date"]<= d]        
        positions, _ = build_positions(so_far)
        cash = cash_balance(so_far, start_cash)
        holdings = sum(position.qty*prices[d][ticker] for ticker, position in positions.items())
        values.append((d, round(cash + holdings, 2)))
    return values


def daily_returns(values: list[float]) -> list[float]:
    return [(curr-prev)/prev for prev, curr in zip(values, values[1:])]


def max_drawdown(values: list[float]) -> float:
    if not values:
        return 0.0
    peak = values[0]
    worst = 0.0
    for v in values:
        peak = max(peak,v)                
        drawdown = (v-peak)/peak            
        worst = min(worst,drawdown)                
    return worst


def save_chart(values: list[tuple[str, float]], path: str) -> None:
    """Save a line chart of portfolio value over time."""
    ...  # Day 14 (17 Dec)


if __name__ == "__main__":
    main()