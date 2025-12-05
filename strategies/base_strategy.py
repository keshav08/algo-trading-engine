from abc import ABC, abstractmethod
import logging
from typing import Any, Dict
from utils.logger import setup_logger

class BaseStrategy(ABC):
    """
    Abstract Base Class for all trading strategies.
    Users should inherit from this class and implement the abstract methods.
    """

    def __init__(self, name: str, params: Dict[str, Any] = None):
        """
        Initialize the strategy.
        :param name: Unique name for the strategy instance.
        :param params: Dictionary of strategy-specific parameters (e.g., {'period': 14}).
        """
        self.name = name
        self.params = params or {}
        self.logger = setup_logger(name=f"Strategy_{name}")
        self.position = 0
        self.initialized = False
        self.logger.info(f"Strategy {name} instantiated with params: {self.params}")

    def initialize(self):
        """
        Perform any setup required before the strategy starts (e.g., pre-loading data).
        """
        self.logger.info("Initializing strategy...")
        self.initialized = True

    @abstractmethod
    def on_data(self, data: Any):
        """
        Called when new market data is received.
        Core logic for signal generation goes here.
        :param data: A data object (could be a dictionary, pandas Series, or custom object).
        """
        pass

    @abstractmethod
    def on_order_filled(self, trade_details: Any):
        """
        Called when an order placed by this strategy is filled.
        Use this to update internal position state.
        """
        pass

    @abstractmethod
    def on_order_rejected(self, reason: str):
        """
        Called when an order is rejected (by RiskManager or Broker).
        """
        pass

    def log(self, message: str, level=logging.INFO):
        """
        Helper method to log messages.
        """
        self.logger.log(level, message)

    def set_position(self, quantity: int):
        """
        Update the strategy's internal knowledge of its position.
        """
        self.position = quantity
        self.logger.info(f"Position updated to {self.position}")

    def generate_signal(self, signal_type: str, quantity: int, price: float = None):
        """
        Helper to structure a signal event to be sent to the execution engine.
        """
        return {
            "strategy": self.name,
            "signal": signal_type, # 'BUY', 'SELL', 'EXIT'
            "quantity": quantity,
            "price": price,
            "timestamp": "TODO: Add timestamp"
        }
