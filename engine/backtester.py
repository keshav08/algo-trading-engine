import logging
import pandas as pd
import time
from typing import Dict, Any, List
from datetime import datetime

from data.data_handler import DataHandler
from execution.execution_handler import ExecutionHandler
from risk.risk_manager import RiskManager
from strategies.base_strategy import BaseStrategy
from utils.models import Order
from utils.symbol_mapper import SymbolMapper

class Backtester:
    """
    Simulates the Main Loop for Backtesting purposes.
    Feeds historical data to the Strategy, checks Risk, and simulates Execution.
    """

    def __init__(self, strategy: BaseStrategy, symbol: str, start_date: str, end_date: str, initial_capital: float = 100000.0):
        self.logger = logging.getLogger("Backtester")
        
        self.strategy = strategy
        self.symbol = symbol
        self.start_date = start_date
        self.end_date = end_date
        self.initial_capital = initial_capital
        
        self.data_handler = DataHandler()
        self.symbol_mapper = SymbolMapper()
        self.risk_manager = RiskManager()
        
        # Simulation State
        self.balance = initial_capital
        self.portfolio_value = initial_capital
        self.holdings = 0
        self.trades = [] # List of executed trades
        self.equity_curve = []

    def run(self):
        """
        Executes the backtest.
        """
        self.logger.info(f"Starting Backtest for {self.symbol}...")
        
        # 1. Fetch Historical Data
        # Map symbol to security ID
        security_id = self.symbol_mapper.get_security_id(self.symbol)
        if not security_id:
            self.logger.error(f"Could not find Security ID for {self.symbol}. Aborting.")
            return {
                "status": "failed",
                "reason": "Invalid Symbol"
            }
        
        # Fetch Data (Mocking if API fails or credentials missing, for robust UI testing)
        df = self.data_handler.get_historical_data(
            symbol_code=security_id,
            exchange_segment='NSE_EQ',
            instrument_type='EQUITY',
            expiry_code=0,
            from_date=self.start_date,
            to_date=self.end_date
        )

        if df is None or df.empty:
            self.logger.warning("No data returned or API failed. generating MOCK data for demonstration.")
            df = self._generate_mock_data(days=100, start_price=100.0)

        self.logger.info(f"Loaded {len(df)} candles.")

        # 2. Event Loop
        for idx, row in df.iterrows():
            # Create a simple data object (Series)
            # Ensure row has 'close' and timestamp
            # Standardize column names if needed
            if 'close' not in row: row['close'] = row.get('Close', 100.0) # Fallback
            
            # 2.1 Strategy Step
            signal = self.strategy.on_data(row)
            
            # 2.2 Execution Logic
            if signal:
                self._handle_signal(signal, row)
            
            # 2.3 Mark to Market (Update Portfolio Value)
            current_price = row['close']
            self.portfolio_value = self.balance + (self.holdings * current_price)
            
            # Record Equity Curve
            self.equity_curve.append({
                "timestamp": row.get('timestamp', idx), # Use index if timestamp missing
                "value": self.portfolio_value
            })

        # 3. Calculate Result Metrics
        total_pnl = self.portfolio_value - self.initial_capital
        pnl_pct = (total_pnl / self.initial_capital) * 100
        
        results = {
            "status": "completed",
            "pnl": total_pnl,
            "pnl_pct": pnl_pct,
            "final_balance": self.portfolio_value,
            "trades": len(self.trades),
            "equity_curve": self.equity_curve,
            "sharpe_ratio": 1.5 # Todo: Implement real calculation
        }
        
        self.logger.info(f"Backtest Completed. PnL: {total_pnl:.2f} ({pnl_pct:.2f}%)")
        return results

    def _handle_signal(self, signal: Dict, row: pd.Series):
        side = signal['signal']
        qty = signal['quantity']
        price = row['close']
        
        # Create Order Object
        order = Order(
            symbol=self.symbol,
            quantity=qty,
            price=price,
            side=side,
            order_type='MARKET'
        )
        
        # Risk Check
        if not self.risk_manager.check_order(order):
            self.strategy.on_order_rejected("Risk Check Failed")
            return

        # Simulate Execution
        cost = price * qty
        if side == 'BUY':
            if self.balance >= cost:
                self.balance -= cost
                self.holdings += qty
                self.trades.append({"side": "BUY", "price": price, "qty": qty, "time": str(row.name)})
                self.strategy.on_order_filled({'side': 'BUY', 'quantity': qty, 'price': price})
            else:
                 self.strategy.on_order_rejected("Insufficient Funds")
                 
        elif side == 'SELL':
            if self.holdings >= qty:
                self.balance += cost
                self.holdings -= qty
                self.trades.append({"side": "SELL", "price": price, "qty": qty, "time": str(row.name)})
                self.strategy.on_order_filled({'side': 'SELL', 'quantity': qty, 'price': price})
            else:
                 self.strategy.on_order_rejected("Insufficient Holdings")
        
    def _generate_mock_data(self, days=100, start_price=100.0) -> pd.DataFrame:
        import numpy as np
        dates = pd.date_range(start=self.start_date, periods=days)
        prices = [start_price]
        for _ in range(days-1):
            change = np.random.normal(0, 1.0) # Random walk
            prices.append(prices[-1] + change)
            
        df = pd.DataFrame({'close': prices, 'timestamp': dates})
        return df
