import pandas as pd
import logging
from strategies.base_strategy import BaseStrategy
from utils.models import Order
from typing import Dict, Any

class MovingAverageCrossover(BaseStrategy):
    """
    A simple strategy that buys when the Fast MA crosses above the Slow MA,
    and sells when the Fast MA crosses below the Slow MA.
    """

    def __init__(self, name: str, params: Dict[str, Any] = None):
        super().__init__(name, params)
        self.fast_period = params.get('fast_period', 10)
        self.slow_period = params.get('slow_period', 50)
        self.qty = params.get('quantity', 1)
        self.symbol = params.get('symbol', 'NIFTY') # Default, usually set per instance
        
        # State
        self.data_history = []
        self.current_idx = 0

    def on_data(self, data: pd.Series):
        """
        Processes a new candle/data point.
        Expected data format: Series with 'close', 'timestamp'
        """
        # Append new data point
        self.data_history.append(data)
        
        # We need enough data to calculate the slow MA
        if len(self.data_history) < self.slow_period:
            return None

        # Convert to DataFrame for easier calculation
        # Opt: In a real HFT loop, we'd optimize this using rolling windows without re-creating DF
        df = pd.DataFrame(self.data_history)
        
        # Calculate Indicators
        df['fast_ma'] = df['close'].rolling(window=self.fast_period).mean()
        df['slow_ma'] = df['close'].rolling(window=self.slow_period).mean()
        
        # Get latest values
        curr_fast = df['fast_ma'].iloc[-1]
        curr_slow = df['slow_ma'].iloc[-1]
        prev_fast = df['fast_ma'].iloc[-2]
        prev_slow = df['slow_ma'].iloc[-2]
        
        curr_price = data['close']
        
        signal = None
        
        # Check for Crossover (Golden Cross)
        if prev_fast <= prev_slow and curr_fast > curr_slow:
            # Check if we are not already long
            if self.position <= 0:
                self.logger.info(f"Signal BUY: Fast {curr_fast:.2f} > Slow {curr_slow:.2f}")
                signal = self.generate_signal('BUY', self.qty, curr_price)

        # Check for Crossunder (Death Cross)
        elif prev_fast >= prev_slow and curr_fast < curr_slow:
             if self.position >= 0:
                self.logger.info(f"Signal SELL: Fast {curr_fast:.2f} < Slow {curr_slow:.2f}")
                signal = self.generate_signal('SELL', self.qty, curr_price)
        
        return signal

    def on_order_filled(self, trade_details: Any):
        side = trade_details.get('side')
        qty = trade_details.get('quantity')
        
        if side == 'BUY':
            self.position += qty
        elif side == 'SELL':
            self.position -= qty
        
        self.logger.info(f"Order Filled: {side} {qty}. New Position: {self.position}")

    def on_order_rejected(self, reason: str):
        self.logger.warning(f"Order Rejected: {reason}")
