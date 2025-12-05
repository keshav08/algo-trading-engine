from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class Order:
    symbol: str
    quantity: int
    price: float  # Estimated price for market orders or limit price
    side: str  # 'BUY' or 'SELL'
    order_type: str = 'MARKET'
    timestamp: datetime = datetime.now()
