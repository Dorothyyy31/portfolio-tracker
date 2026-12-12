from project import Position, parse_trade, load_trades, load_prices, build_positions, cash_balance
import pytest
import project

def test_parse_trade():
    row = {"date": " 2026-11-02 ", "side": " buy ", "qty": "50", "ticker": "AAPL", "price": "180"}
    assert parse_trade(row) == {"date":"2026-11-02", "side": "BUY", "qty": 50, "ticker": "AAPL", "price":180.0}
    for bad in [{"date":"2026-11-56", "side": "BUY", "qty": "50", "ticker": "AAPL", "price":"180.0"},
                {"date":"2026-11-02", "side": "HOLD", "qty": "50", "ticker": "AAPL", "price":"180.0"},
                {"date":"2026-11-02", "side": "BUY", "qty": "0", "ticker": "AAPL", "price":"180.0"},
                {"date":"2026-11-02", "side": "BUY", "qty": "50", "ticker": "aapl", "price":"180.0"},
                {"date":"2026-11-02", "side": "BUY", "qty": "50", "ticker": "AAPL", "price":"DOG"}]:
        with pytest.raises(ValueError):
            parse_trade(bad)     

def test_load_trades(tmp_path):
    path = tmp_path / "trades.csv"
    path.write_text("date,side,qty,ticker,price\n"
                    "2026-11-05,BUY,10,MSFT,400\n"
                    "2026-11-02,BUY,50,AAPL,180\n")
    trades = load_trades(str(path))
    assert trades == [{"date":"2026-11-02", "side": "BUY", "qty": 50, "ticker": "AAPL", "price":180.0},
                      {"date":"2026-11-05", "side": "BUY", "qty": 10, "ticker": "MSFT", "price":400.0}]

def test_load_prices(tmp_path):
    path = tmp_path / "prices.csv"
    path.write_text("date,AAPL,MSFT\n"
                    "2026-11-02,180.0,410.0\n"
                    "2026-11-05,190.0,420.0\n")
    prices = load_prices(str(path))
    assert prices == {"2026-11-02":{"AAPL":180.0,"MSFT":410.0},
                    "2026-11-05":{"AAPL":190.0,"MSFT":420.0}}
    bad = tmp_path / "bad.csv"
    bad.write_text("date,AAPL,MSFT\n"
                    "2026-11-02,abc,410.0\n"
                    "2026-11-05,190.0,420.0\n")
    with pytest.raises(ValueError):
        load_prices(str(bad))

def test_buy():
    p = Position("AAPL",50,180.0)
    p.buy(30,190.0)
    assert p.qty == 80
    assert p.avg_price == 183.75
    p = Position("NVDA", 0, 140.0)
    p.buy(10, 200.0)
    assert p.avg_price ==  200.0
    with pytest.raises(ValueError):
        p.buy(0,200.0)
    with pytest.raises(ValueError):
        p.buy(10,0.0)

def test_sell():
    p = Position("AAPL",60,183.75)
    profit = p.sell(20,188.0)
    assert p.qty == 40
    assert p.avg_price == 183.75
    assert profit == 85
    p = Position("NVDA", 50, 137.0)
    assert p.sell(25, 132.5) == -112.5
    p.sell(25,132.5)
    assert p.qty == 0
    with pytest.raises(ValueError):
        p.sell(1, 130.0)
    with pytest.raises(ValueError):
        p.sell(0, 130.0)

def test_build_positions():
    trades = [
        {"date": "2026-11-02", "side": "BUY",  "qty": 50, "ticker": "AAPL", "price": 180.0},
        {"date": "2026-11-09", "side": "SELL", "qty": 20, "ticker": "AAPL", "price": 188.0},
        {"date":"2026-11-10", "side":"BUY","qty":2,"ticker":"NVDA","price":160},
        {"date":"2026-11-10", "side":"SELL","qty":1,"ticker":"NVDA","price":170}
    ]
    positions,realised = build_positions(trades)
    assert positions["AAPL"].qty == 30
    assert positions["AAPL"].avg_price == 180.0
    assert positions["NVDA"].qty == 1
    assert positions["NVDA"].avg_price == 160
    assert realised == 170
    with pytest.raises(ValueError):
        build_positions([{"date": "2026-11-02", "side": "SELL", "qty": 5, "ticker": "MSFT", "price": 400.0}])

def test_cash_balance():
    trades = [
    {"date": "2026-11-02", "side": "BUY",  "qty": 50, "ticker": "AAPL", "price": 180.00},
    {"date": "2026-11-02", "side": "BUY",  "qty": 20, "ticker": "NVDA", "price": 140.00},
    {"date": "2026-11-04", "side": "BUY",  "qty": 30, "ticker": "MSFT", "price": 415.00},
    {"date": "2026-11-06", "side": "BUY",  "qty": 30, "ticker": "NVDA", "price": 135.00},
    {"date": "2026-11-09", "side": "SELL", "qty": 20, "ticker": "AAPL", "price": 188.00},
    {"date": "2026-11-11", "side": "SELL", "qty": 25, "ticker": "NVDA", "price": 132.50},
    {"date": "2026-11-12", "side": "BUY",  "qty": 10, "ticker": "MSFT", "price": 425.00}
    ]
    assert cash_balance(trades,50000) == 24522.5
    assert cash_balance(trades,28300) == 2822.5
    with pytest.raises(ValueError):
        cash_balance(trades, 28299.99)
    