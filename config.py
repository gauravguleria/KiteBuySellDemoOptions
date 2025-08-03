# Zerodha Options Trading System Configuration

# API Configuration
API_KEY_ENV = "API_KEY"  # Environment variable name for API key
API_SECRET_ENV = "API_SECRET"  # Environment variable name for API secret

# File Paths
ENV_FILE = ".env"  # Environment variables file
REQUEST_TOKEN_FILE = "request_token.txt"  # File to store request token
ACCESS_TOKEN_FILE = "access_token.txt"  # File to store access token

# Folder Paths
LOGS_FOLDER = "logs"  # Folder to store market data logs
TRADES_FOLDER = "trades"  # Folder to store trade history

# Trading Parameters
DEFAULT_QUANTITY = 1  # Default quantity for options orders
DEFAULT_EXCHANGE = "NFO"  # Default exchange for options
DEFAULT_PRODUCT = "MIS"  # Default product type (MIS for intraday)

# Strategy Parameters
MOMENTUM_SMA_SHORT = 5  # Short period for SMA in momentum strategy
MOMENTUM_SMA_LONG = 20  # Long period for SMA in momentum strategy
VOLATILITY_LOOKBACK_DAYS = 20  # Lookback period for volatility calculation
VOLATILITY_STD_DEV = 2  # Standard deviation multiplier for Bollinger Bands

# Instruments to Trade
TRADING_SYMBOLS = ["NIFTY", "BANKNIFTY"]  # Underlying symbols to trade

# Time Parameters
SESSION_DURATION_MINUTES = 30  # Default trading session duration
TRADE_EXIT_MINUTES = 15  # Default time to exit a trade
API_CALL_INTERVAL_SECONDS = 5  # Interval between API calls

# Logging Configuration
LOG_LEVEL = "INFO"  # Logging level
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"  # Log format