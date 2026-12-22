from project import Position, parse_trade, load_trades, load_prices, build_positions, cash_balance, holdings_rows,portfolio_values,max_drawdown,daily_returns,save_chart
import pytest
import project

def test_parse_trade():
    row = {"date": " 2026-11-02 ", "side": " buy ", "qty": "50", "ticker": "AAPL", "price": "180"}
    assert parse_trade(row) == {"date":"2026-11-02", "side": "BUY", "qty": 50, "ticker": "AAPL", "price":180.0}
    for bad in [{"date":"2026-11-56", "side": "BUY", "qty": "50", "ticker": "AAPL", "price":"180.0"},
                {"date":"2026-11-02", "side": "HOLD", "qty": "50", "ticker": "AAPL", "price":"180.0"},
                {"date":"2026-11-02", "side": "BUY", "qty": "0", "ticker": "AAPL", "price":"180.0"},
                {"date":"2026-11-02", "side": "BUY", "qty": "50", "ticker": "AAPL1", "price":"180.0"},
                {"date":"2026-11-02", "side": "BUY", "qty": "50", "ticker": "AAPL", "price":"DOG"},
                {"date":"2026-11-02", "side":"BUY","qty":"ten","ticker":"AAPL","price":"180.0"}]:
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

def test_load_trades_bad_header(tmp_path):
    path = tmp_path / "trades.csv"
    path.write_text("date,side,quantity,ticker,price\n"
                    "2026-11-02,BUY,50,NVDA,180.0")
    with pytest.raises(ValueError):
        load_trades(str(path))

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

def test_holdings_rows():
    positions = {
        "AAPL": Position("AAPL", 30, 180.0),
        "NVDA": Position("NVDA", 25, 137.0),
        "MSFT": Position("MSFT", 40, 417.5),
        "TSLA": Position("TSLA", 0, 250.0),    
    }
    prices = {"AAPL": 190, "NVDA": 140, "MSFT": 420}

    rows = holdings_rows(positions, prices)
    assert len(rows) == 3                   
    assert rows[0] == ["AAPL", 30, 180.0, 190.0, 5700.0, 300.0, 21.92]   
    assert rows[1] == ["NVDA", 25,137.0,140.0,3500.0,75.0,13.46]
    assert rows[2] == ["MSFT", 40,417.5,420.0,16800.0,100.0,64.62]

    with pytest.raises(ValueError):
        holdings_rows({"AMZN": Position("AMZN", 5, 200)}, prices)

def test_portfolio_values():
    trades = load_trades("trades.csv")
    prices = load_prices("prices.csv")
    values = portfolio_values(trades, prices, 50_000)

    assert len(values) == 10                       
    assert values[0] == ("2026-11-02", 50000.0)    
    assert values[1] == ("2026-11-03", 50189.0)         
    assert values[3] == ("2026-11-05", 50398.0)          
    assert values[-1] == ("2026-11-13", 50601)       

def test_daily_returns():
    assert daily_returns([100, 120, 108, 96, 130, 117]) == pytest.approx([0.2, -0.1, -1/9, 34/96, -0.1])
    assert daily_returns([100]) == []

def test_max_drawdown():
    assert max_drawdown([100, 120, 108, 96, 130, 117]) == pytest.approx(-0.2)
    assert max_drawdown([100, 110, 120]) == 0.0
    assert max_drawdown([90, 120]) == 0.0        
    assert max_drawdown([]) == 0.0

def test_save_chart(tmp_path):
    out = tmp_path / "chart.png"
    save_chart([("2026-11-02",100.0),("2026-11-03",110.0)],out)
    assert out.exists()
    assert out.stat().st_size >0

def test_load_prices_blank(tmp_path):
    path = tmp_path / "prices.csv"
    path.write_text("date,AAPL,NVDA,MSFT\n"
                    "2026-11-02,180.0,195,")            # one row with an empty price
    with pytest.raises(ValueError, match="MSFT on 2026-11-02"):
        load_prices(str(path))