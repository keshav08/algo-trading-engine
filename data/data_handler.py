import logging
import pandas as pd
from dhanhq import dhanhq
from config import settings
from utils.logger import setup_logger
from datetime import datetime
from typing import Optional

class DataHandler:
    """
    Handles data ingestion using DhanHQ.
    Supports fetching historical data for backtesting.
    """
    
    def __init__(self):
        self.logger = setup_logger(name="DataHandler")
        self.client = None
        self._connect_to_broker()

    def _connect_to_broker(self):
        """
        Initializes the DhanHQ client connection for Data API.
        """
        try:
            if settings.DHAN_CLIENT_ID and settings.DHAN_ACCESS_TOKEN:
                self.client = dhanhq(settings.DHAN_CLIENT_ID, settings.DHAN_ACCESS_TOKEN)
                self.logger.info("DataHandler connected to DhanHQ.")
            else:
                self.logger.warning("Dhan credentials missing in DataHandler.")
        except Exception as e:
            self.logger.error(f"DataHandler connection failed: {e}")

    def fetch_historical_metadata(self, exchange='NSE'):
        # Just a helper wrapper if needed
        pass

    def get_historical_data(self, symbol_code: str, exchange_segment: str, instrument_type: str, 
                            expiry_code: int, from_date: str, to_date: str) -> Optional[pd.DataFrame]:
        """
        Fetches historical data (intraday minute charts).
        
        NOTE: Dhan requires specific security IDs.
        For simplicity, I will assume the caller provides the correct Security ID as `symbol_code`.
        """
        if not self.client:
            self.logger.error("Dhan Client is not initialized.")
            return None

        self.logger.info(f"Fetching historical data for {symbol_code} from {from_date} to {to_date}")
        
        try:
            # DhanHQ historical data function signature might valid; checking usage documentation pattern.
            # int_chart_data(security_id, exchange_segment, instrument_type, expiry_code, from_date, to_date)
            # symbol_code should be integer as str or int.
            
            # NOTE: Standard timestamps in Dhan might differ.
            
            response = self.client.intraday_minute_data(
                security_id=symbol_code,
                exchange_segment=exchange_segment, # e.g. 'NSE_EQ' or 'NSE_FNO'
                instrument_type=instrument_type, # e.g. 'EQUITY' or 'FUTCOM'
                # expiry_code=0, # 0 for Equity?
                from_date=from_date, # 'YYYY-MM-DD'
                to_date=to_date
            )
            
            if response['status'] == 'success':
                data = response['data']
                # Data usually list of lists or dicts. We want DataFrame.
                # Expected fields: 'start_Time', 'open', 'high', 'low', 'close', 'volume'
                df = pd.DataFrame(data)
                
                # Convert timestamps if necessary?
                # Dhan returns custom epoch or string format. 
                # Assuming simple structure for now.
                
                return df
            else:
                self.logger.error(f"Error fetching data: {response}")
                return None

        except Exception as e:
            self.logger.error(f"Exception fetch_historical_data: {e}", exc_info=True)
            return None

    def get_market_feed(self, instruments):
        """
        This would set up a WebSocket connection.
        To be implemented for LIVE trading.
        """
        pass
