"""Portfolio Tracker: CS50P Final Project."""

import argparse
import csv
import re
import sys
from datetime import date
from tabulate import tabulate
import matplotlib
matplotlib.use("Agg")             
import matplotlib.pyplot as plt
START_CASH = 50_000
COLUMNS = {"date", "side", "qty", "ticker", "price"}

class Position:
    """A holding in one stock: ticker, quantity and average cost."""
    def __init__(self, ticker, qty, avg_price):
        """Create a position; the setters validate ticker, qty and avg_price."""
        self.ticker = ticker
        self.qty = qty
        self.avg_price = avg_price
  

    def __str__(self):
        """Return the position as text, e.g. "AAPL: 30 @ 180.00"."""
        return f"{self.ticker}: {self.qty} @ {self.avg_price:.2f}"

    # ---------- ticker ----------
    @property
    def ticker(self):
        """The stock symbol, e.g. "AAPL"."""
        return self._ticker

    @ticker.setter
    def ticker(self, ticker):
        """Set the ticker; it must be 1 to 5 capital letters, else ValueError."""
        pattern = r"[A-Z]{1,5}"
        if not re.fullmatch(pattern,ticker):
            raise ValueError("Invalid Ticker")
        self._ticker=ticker


    # ---------- qty ----------
    @property
    def qty(self):
        """The number of shares held."""
        return self._qty


    @qty.setter
    def qty(self, qty):
        """Set the quantity; it must be a whole number >= 0, else ValueError."""
        if not isinstance(qty, int) or qty < 0:
            raise ValueError("Invalid quantity")
        self._qty = qty


    # ---------- avg_price ----------
    @property
    def avg_price(self):
        """The average cost per share."""
        return self._avg_price


    @avg_price.setter
    def avg_price(self, price):
        """Set the average cost; it must be > 0, else ValueError."""

        if price <= 0:
            raise ValueError("Invalid price")
        self._avg_price = price
    

    def buy(self, qty: int, price: float) -> None:       
        """Buy qty shares at price and update the weighted average cost.

        Raises ValueError if qty or price is not positive.
        """
        if qty <=0 or price<=0:
            raise ValueError("Invalid quantity or price")
        else:
            total_qty=self._qty+qty
            weighted_avg_price = (self._qty * self._avg_price + qty * price) / total_qty
            self.qty=total_qty
            self.avg_price=weighted_avg_price
            
    def sell(self, qty: int, price: float) -> float:
        """Sell qty shares at price and return the realised profit or loss.

        The average cost does not change. Raises ValueError if qty or price is
        not positive, or if qty is more than the shares held.
        """
        if qty <=0 or price<=0:
            raise ValueError("Invalid quantity or price")
        elif qty > self.qty:
            raise ValueError(f"Cannot sell {qty} {self.ticker}: only {self.qty} held")
        else:
            profit = (price-self.avg_price)*qty
            self.qty=self.qty-qty
        return profit



def main() -> None:
    """Read the command-line options, then print holdings, cash, P&L and risk.

    Saves a chart too if --chart is given. Exits with a one-line message on
    a missing file or invalid data.
    """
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
    if args.chart:
        save_chart(pairs,args.chart)
        print(f"chart saved to {args.chart}")

def parse_trade(row: dict[str, str]) -> dict:
    """Validate one CSV row (date, side, qty, ticker, price) and convert its types."""
    if None in row.values():
        raise ValueError("A trade row has missing values")
    trade_date = row['date'].strip()
    date.fromisoformat(trade_date)
    side = row["side"].strip().upper()
    if side not in {"BUY", "SELL"}:
        raise ValueError(f"Invalid side:{row['side']}")
    ticker = row["ticker"].strip().upper()
    if not re.fullmatch(r"^[A-Z]{1,5}$", ticker):
        raise ValueError(f"Invalid ticker: {row['ticker']}")
    try:
        qty = int(row["qty"])
        price = float(row["price"])
    except ValueError:
        raise ValueError(f"Invalid quantity or price on {trade_date}: {row['qty']}, {row['price']}")
    if qty <= 0 or price <= 0:
        raise ValueError(f"Invalid quantity or price: {row['qty']}, {row['price']}")
    return {"date":trade_date,"side": side, "qty": qty, "ticker": ticker, "price": price}


def load_trades(path: str) -> list[dict]:
    """Read trades.csv and return validated trades, sorted by date."""
    with open(path, encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        missing = COLUMNS - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path} is missing columns: {', '.join(sorted(missing))}")
        return sorted((parse_trade(row) for row in reader), key=lambda trade:trade["date"])
    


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
                    try:
                        innerdict.update({key:float(value)})
                    except (ValueError, TypeError):
                        raise ValueError(f"Invalid price for {key} on {trade_date}")
            prices[trade_date] = innerdict
    if not prices:
        raise ValueError(f"{path} has no price")
    return prices


def build_positions(trades: list[dict]) -> tuple[dict[str, Position], float]:
    """Replay trades in order and return ({ticker: Position}, total realised P&L)."""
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
    """Return the cash left after all trades, starting from start_cash.

    Raises ValueError if a BUY would make cash negative.
    """
    cash = start_cash
    for trade in trades:
        amount = trade['qty']*trade['price']
        if trade["side"] == "BUY":
            cash -= amount
            if cash < 0:
                raise ValueError(f"Not enough cash on {trade['date']} to buy {trade['qty']} {trade['ticker']}")
        else:
            cash += amount
    return round(cash,2)


def holdings_rows(positions: dict[str, Position], prices: dict[str, float]) -> list[list]:
    """Return table rows: ticker, qty, avg cost, price, value, unrealised P&L, weight %.

    prices is one day's closes, {ticker: close}. Positions with qty 0 are
    skipped. Raises ValueError if a held ticker has no price.
    """
    total = 0
    
    for ticker, position in positions.items():
        if position.qty == 0:
            continue
        elif ticker not in prices:
            raise ValueError(f"No price for {ticker}")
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
    """Return [(date, cash + holdings value)] for every price date, in date order.

    Each date counts only the trades made on or before it.
    """
    values = []
    for d in sorted(prices):                                  
        so_far = [t for t in trades if t["date"]<= d]        
        positions, _ = build_positions(so_far)
        cash = cash_balance(so_far, start_cash)
        holdings = sum(position.qty*prices[d][ticker] for ticker, position in positions.items())
        values.append((d, round(cash + holdings, 2)))
    return values


def daily_returns(values: list[float]) -> list[float]:
    """Return each day's change as a fraction, (today - yesterday) / yesterday."""
    return [(curr-prev)/prev for prev, curr in zip(values, values[1:])]


def max_drawdown(values: list[float]) -> float:
    """Return the biggest fall from a running peak, as a negative fraction.

    0.0 for an empty list or a series that never falls.
    """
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
    """Save a line chart of portfolio value over time to path (a PNG file)."""
    dates = [d for d,_ in values]
    totals = [t for _, t in values]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(dates, totals, marker="o")
    ax.set_title("Portfolio value")
    ax.set_xlabel("Date")
    ax.set_ylabel("Value ($)")               
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)                   


if __name__ == "__main__":
    main()