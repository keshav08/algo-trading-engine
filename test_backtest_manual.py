from engine.backtester import Backtester
from strategies.ma_crossover import MovingAverageCrossover
import logging

# Setup Logging to Console
logging.basicConfig(level=logging.INFO)

def run_test():
    print("--- Running Test Backtest ---")
    
    # Strategy
    strategy = MovingAverageCrossover(name="TestMA", params={'symbol': 'TCS', 'fast_period': 5, 'slow_period': 15, 'quantity': 10})
    
    # Engine
    engine = Backtester(
        strategy=strategy,
        symbol="TCS",
        start_date="2024-01-01",
        end_date="2024-01-05", # Short period
        initial_capital=100000
    )
    
    result = engine.run()
    print("Result Status:", result['status'])
    print("PnL:", result.get('pnl'))
    print("Trades:", result.get('trades'))
    
if __name__ == "__main__":
    run_test()
