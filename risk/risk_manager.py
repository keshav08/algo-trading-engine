import logging
from typing import Dict, Optional
from utils.logger import setup_logger
from config import settings
from utils.models import Order

class RiskManager:
    """
    The RiskManager enforces trading limits and risk parameters to ensure
    capital preservation. It acts as a gatekeeper before orders are executed.
    """

    def __init__(self):
        self.logger = setup_logger(name="RiskManager")
        self.current_daily_loss = 0.0
        self.open_positions: Dict[str, int] = {}  # Symbol -> Quantity
        self.logger.info("RiskManager initialized.")

    def update_daily_mnm(self, pnl: float):
        """
        Updates the current daily profit/loss.
        Should be called by the ExecutionHandler or MainLoop when a trade is closed.
        """
        if pnl < 0:
            self.current_daily_loss += abs(pnl)
        # Note: Depending on logic, we might want to net off gains, but strict risk 
        # often tracks gross loss or net loss. Here we track net daily loss if negative.
        # Simple implementation: accumulate loss.
        # If PnL is positive, we might want to reduce the daily loss counter if we are tracking "Drawdown from peak" 
        # or just "Net PnL for the day". 
        # For safety, let's track "Net Daily PnL" and check if it violates max loss.
        # Actually, let's refine: `current_daily_loss` usually aims to stop trading if we lose $X in a day.
        
        # Simpler approach for this method:
        # PnL comes in.
        # If we are strictly counting losses towards a limit:
        # self.daily_pnl += pnl
        pass 

    def update_position(self, symbol: str, quantity: int):
        """
        Updates the internal tracking of open positions.
        """
        current_qty = self.open_positions.get(symbol, 0)
        self.open_positions[symbol] = current_qty + quantity
        self.logger.info(f"Position updated for {symbol}: {self.open_positions[symbol]}")

    def check_order(self, order: Order) -> bool:
        """
        Validates an order against risk parameters.
        Returns True if the order is safe to execute, False otherwise.
        """
        try:
            self.logger.info(f"Checking order: {order}")

            # 1. Check Daily Loss Limit
            # Note: In a real system, we'd need to fetch the current live PnL.
            # Here we rely on an accumulator variable for demonstration.
            if self.current_daily_loss >= settings.MAX_DAILY_LOSS:
                self.logger.error(f"Order rejected: Daily loss limit reached ({self.current_daily_loss} >= {settings.MAX_DAILY_LOSS})")
                return False

            # 2. Check Order Capital Allocation
            estimated_value = order.price * order.quantity
            if estimated_value > settings.MAX_CAPITAL_PER_TRADE:
                self.logger.error(f"Order rejected: Capital per trade exceeded ({estimated_value} > {settings.MAX_CAPITAL_PER_TRADE})")
                return False

            # 3. Check Position Sizing (Max quantity per symbol)
            current_qty = self.open_positions.get(order.symbol, 0)
            # Calculate projected quantity
            if order.side.upper() == 'BUY':
                projected_qty = current_qty + order.quantity
            else: # SELL
                # Assuming simple long/short netting or strictly checking absolute size
                projected_qty = current_qty - order.quantity
            
            if abs(projected_qty) > settings.MAX_POSITION_SIZE:
                self.logger.error(f"Order rejected: Max position size exceeded for {order.symbol} (Projected: {abs(projected_qty)} > {settings.MAX_POSITION_SIZE})")
                return False

            # 4. Check inputs validity
            if order.quantity <= 0:
                 self.logger.error(f"Order rejected: Invalid quantity {order.quantity}")
                 return False
            
            if order.price <= 0:
                self.logger.error(f"Order rejected: Invalid price {order.price}")
                return False

            self.logger.info("Order passed risk checks.")
            return True

        except Exception as e:
            self.logger.critical(f"Error checking order risks: {e}", exc_info=True)
            return False

    def add_stop_loss(self, order: Order) -> Order:
        """
        Calculates and attaches a stop-loss price if one isn't inherent in the strategy.
        This is a helper to enforce a hard stop at the engine level.
        (Implementation depends on if broker supports OCO or attached stops).
        For now, we log what the stop should be.
        """
        risk_amount = order.price * settings.DEFAULT_STOP_LOSS_PCT
        if order.side.upper() == 'BUY':
            stop_price = order.price - risk_amount
        else:
            stop_price = order.price + risk_amount
        
        # Ensure prices are rounded correctly based on tick size (omitted for now)
        self.logger.info(f"Calculated default stop-loss for {order.symbol} at {stop_price:.2f}")
        return stop_price
