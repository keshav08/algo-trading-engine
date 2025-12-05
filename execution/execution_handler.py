import logging
import pandas as pd
from dhanhq import dhanhq
from config import settings
from utils.logger import setup_logger
from utils.models import Order
from typing import Optional, Dict

class ExecutionHandler:
    """
    Handles interactions with the Broker API (DhanHQ).
    Allows placing orders, canceling orders, and fetching order status.
    """

    def __init__(self):
        self.logger = setup_logger(name="ExecutionHandler")
        self.client = None
        
        self._connect_to_broker()

    def _connect_to_broker(self):
        """
        Initializes the DhanHQ client connection.
        """
        try:
            if not settings.DHAN_CLIENT_ID or not settings.DHAN_ACCESS_TOKEN:
                self.logger.warning("Dhan credentials not found. ExecutionHandler starting in Sandbox/Mock mode.")
                return

            self.client = dhanhq(settings.DHAN_CLIENT_ID, settings.DHAN_ACCESS_TOKEN)
            self.logger.info("Successfully connected to DhanHQ.")
            
        except Exception as e:
            self.logger.critical(f"Failed to connect to DhanHQ: {e}", exc_info=True)

    def place_order(self, order: Order) -> Optional[str]:
        """
        Places an order via the broker API.
        :param order: An Order object confirming to the internal model.
        :return: Order ID if successful, None otherwise.
        """
        if not self.client:
            self.logger.warning(f"Mocking {order.side} for {order.symbol} Qty: {order.quantity}")
            return "MOCK_ORDER_123"

        try:
            # Map internal Order Side to Dhan Transaction Type
            txn_type = self.client.BUY if order.side.upper() == 'BUY' else self.client.SELL
            
            # Map internal Order Type to Dhan parameters
            # Assuming EQUITY for now. Can be expanded for F&O.
            exchange_segment = self.client.NSE
            
            # Use 'MARKET' or 'LIMIT' based on order.order_type
            order_type = self.client.MARKET if order.order_type.upper() == 'MARKET' else self.client.LIMIT
            
            response = self.client.place_order(
                security_id=order.symbol, # NOTE: Dhan uses Security ID (Number), not Symbol (String). Mapping needed.
                exchange_segment=exchange_segment,
                transaction_type=txn_type,
                quantity=order.quantity,
                order_type=order_type,
                product_type=self.client.INTRADAY, # Defaulting to INTRADAY
                
                # Limit price only if LIMIT order
                price=order.price if order.order_type.upper() == 'LIMIT' else 0
            )

            if response['status'].lower() == 'success':
                order_id = response['data']['orderId']
                self.logger.info(f"Order placed successfully: Order ID {order_id}")
                return order_id
            else:
                self.logger.error(f"Order placement failed: {response}")
                return None

        except Exception as e:
            self.logger.error(f"Exception during order placement: {e}", exc_info=True)
            return None

    def get_positions(self):
        """
        Fetches current open positions.
        """
        if not self.client:
            return {}
        
        try:
             # Fetches net positions
             return self.client.get_positions()
        except Exception as e:
            self.logger.error(f"Error fetching positions: {e}")
            return {}

    def get_holdings(self):
        """
        Fetches holdings (CNC).
        """
        if not self.client:
            return {}
        try:
            return self.client.get_holdings()
        except Exception as e:
            self.logger.error(f"Error fetching holdings: {e}")
            return {}
