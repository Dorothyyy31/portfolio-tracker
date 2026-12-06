from project import Position, parse_trade, load_trades, load_prices, build_positions
import pytest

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