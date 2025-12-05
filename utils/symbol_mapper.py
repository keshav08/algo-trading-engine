import pandas as pd
import requests
import os
import logging
from config import settings
from utils.logger import setup_logger

class SymbolMapper:
    """
    Handles mapping between human-readable tickers (e.g., 'TCS', 'NIFTY 50') 
    and DhanHQ's internal Security IDs.
    """

    def __init__(self, auto_load=True):
        self.logger = setup_logger(name="SymbolMapper")
        self.df = None
        if auto_load:
            self.load_scrip_master()

    def load_scrip_master(self, force_download=False):
        """
        Loads the Scrip Master CSV. Downloads it if not present or forced.
        """
        try:
            if force_download or not os.path.exists(settings.SCRIP_MASTER_PATH):
                self._download_scrip_master()
            
            self.logger.info(f"Loading Scrip Master from {settings.SCRIP_MASTER_PATH}...")
            # Use low_memory=False to avoid mixed type warnings if file is huge
            self.df = pd.read_csv(settings.SCRIP_MASTER_PATH, low_memory=False)
            
            # Create standardized columns for easier lookup
            # Dhan CSV cols: SEM_EXM_EXCH_ID, SEM_SMST_SECURITY_ID, SEM_INSTRUMENT_NAME, SEM_TRADING_SYMBOL, SEM_CUSTOM_SYMBOL
            # We care mostly about: 'SEM_SMST_SECURITY_ID' (id), 'SEM_TRADING_SYMBOL' (symbol), 'SEM_EXM_EXCH_ID' (exchange)
            
            # Fast lookups:
            # clean up column names if needed or just usage raw strings
            self.logger.info(f"Scrip Master loaded. Total records: {len(self.df)}")
        
        except Exception as e:
            self.logger.critical(f"Failed to load Scrip Master: {e}", exc_info=True)

    def _download_scrip_master(self):
        """
        Downloads the latest Scrip Master from Dhan.
        """
        self.logger.info("Downloading latest Scrip Master...")
        try:
            response = requests.get(settings.SCRIP_MASTER_URL)
            response.raise_for_status()
            
            # Ensure directory exists
            os.makedirs(os.path.dirname(settings.SCRIP_MASTER_PATH), exist_ok=True)
            
            with open(settings.SCRIP_MASTER_PATH, 'wb') as f:
                f.write(response.content)
            self.logger.info("Download completed.")
        except Exception as e:
            self.logger.error(f"Error downloading Scrip Master: {e}")
            raise

    def get_security_id(self, symbol: str, exchange='NSE') -> str:
        """
        Returns the Security ID for a given Trading Symbol.
        Example: 'TCS' -> '11536'
        """
        if self.df is None:
            self.logger.error("Scrip Master not loaded.")
            return None

        # Filter by Exchange first (optimisation)
        # Dhan Exchange IDs: NSE -> 'NSE', BSE -> 'BSE'
        # Note: In CSV it is 'SEM_EXM_EXCH_ID'
        
        try:
            # Case-insensitive match on Symbol
            mask = (self.df['SEM_TRADING_SYMBOL'] == symbol) & (self.df['SEM_EXM_EXCH_ID'] == exchange)
            result = self.df[mask]
            
            if result.empty:
                # Try finding without exchange if restrictive
                # Or maybe user passed 'TCS-EQ' instead of 'TCS'
                self.logger.warning(f"Symbol {symbol} not found on {exchange}.")
                return None
            
            # Return the first match's Security ID
            # 'SEM_SMST_SECURITY_ID'
            security_id = str(result.iloc[0]['SEM_SMST_SECURITY_ID'])
            return security_id

        except Exception as e:
            self.logger.error(f"Error looking up Token: {e}")
            return None

    def get_symbol(self, security_id: str, exchange='NSE') -> str:
        """
        Returns the Trading Symbol for a given Security ID.
        """
        if self.df is None: return None
        
        try:
            # Security ID column might be int in CSV
            mask = (self.df['SEM_SMST_SECURITY_ID'].astype(str) == str(security_id)) & (self.df['SEM_EXM_EXCH_ID'] == exchange)
            result = self.df[mask]
            
            if result.empty: return None
            
            return result.iloc[0]['SEM_TRADING_SYMBOL']
        except Exception as e:
            self.logger.error(f"Error looking up Symbol: {e}")
            return None

    def search_symbols(self, query: str, limit=5):
        """
        Helper for UI/CLI to autocomplete symbols.
        """
        if self.df is None: return []
        
        try:
            # Simple string contains
            mask = self.df['SEM_TRADING_SYMBOL'].str.contains(query, case=False, na=False)
            results = self.df[mask].head(limit)
            return results[['SEM_TRADING_SYMBOL', 'SEM_SMST_SECURITY_ID', 'SEM_EXM_EXCH_ID']].to_dict('records')
        except Exception as e:
            return []
