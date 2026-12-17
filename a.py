from project import load_trades, build_positions
positions, realised = build_positions(load_trades("trades.csv"))
for p in positions.values():
    print(p)
print(realised)