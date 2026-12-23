# Portfolio Tracker

A command-line tool that reads a list of stock trades and daily closing prices, then reports your holdings, cash, profit and loss, total return and maximum drawdown. It can also save a chart of the portfolio's value over time.

## Install

Requires Python 3.11 or later.

```
python -m pip install -r requirements.txt
```

## Run

```
python project.py trades.csv prices.csv
python project.py trades.csv prices.csv --cash 60000 --chart value.png
```

| Option | Meaning | Default |
|---|---|---|
| `--cash` | Starting cash in dollars | 50000 |
| `--chart` | Save a line chart to this PNG file | no chart |

Example output with the sample data (made-up trades and prices):

```
Holdings on 2026-11-13
Ticker      Qty    Avg Cost    Price     Value    Unrealised P&L    Weight %
--------  -----  ----------  -------  --------  ----------------  ----------
AAPL         30      180.00   190.40   5712.00            312.00       21.90
NVDA         25      137.00   139.30   3482.50             57.50       13.35
MSFT         40      417.50   422.10  16884.00            184.00       64.74
Cash: 24,522.50
Realised P&L: 47.50
Total return: 1.20%
Max drawdown: -0.87%
```

## Input files

**trades.csv** has one row per trade: `date,side,qty,ticker,price`. Dates are `YYYY-MM-DD` and side is `BUY` or `SELL`.

**prices.csv** has a `date` column, then one column of closing prices per ticker.

Bad input, such as a missing column, a blank price or selling more shares than you hold, stops the program with a one-line message that says what is wrong.

## Files

- `project.py`: the `Position` class (average cost, buy, sell) and the functions that load files, replay trades and calculate results
- `test_project.py`: 14 pytest tests, including bad-input cases
- `trades.csv`, `prices.csv`: sample data
- `requirements.txt`: tabulate and matplotlib

Run the tests with `python -m pytest test_project.py`.

## Design choices

- **No borrowing.** A buy that would make cash negative raises an error.
- **Average cost.** Buying more shares updates the weighted average cost; selling does not change it.
- **Sold-out positions are hidden** from the holdings table to keep it readable.
- **Drawdown uses a running peak**, so only falls that come after a high are counted.
- **Reuse over speed.** Daily values are found by replaying all trades up to each date with the same tested functions. This is simple and reliable, but slow for years of data.

## Credits

Started as a CS50P project idea. Built with guidance and some documentation from Claude, an AI assistant.
