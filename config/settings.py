import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Trading Limits
MAX_CAPITAL_PER_TRADE = 10000.0  # Maximum capital to allocate for a single trade
MAX_DAILY_LOSS = 5000.0          # Maximum allowed loss per day
MAX_POSITION_SIZE = 100          # Maximum number of shares/contracts per position

# Risk Parameters
DEFAULT_STOP_LOSS_PCT = 0.02     # 2% stop loss
DEFAULT_TAKE_PROFIT_PCT = 0.05   # 5% take profit

# API Credentials
DHAN_CLIENT_ID = os.getenv("DHAN_CLIENT_ID")
DHAN_ACCESS_TOKEN = os.getenv("DHAN_ACCESS_TOKEN")

# Database
DB_PATH = "trading_data.db"

# Scrip Master (Symbol Mapping)
SCRIP_MASTER_URL = "https://images.dhan.co/api-data/api-scrip-master.csv"
SCRIP_MASTER_PATH = "data/dhan_scrip_master.csv"
