# Zerodha Options Trading System

A simple and modular options trading system for Zerodha, designed to implement trading strategies, execute orders, and log market data.

## Features

- Zerodha authentication with request token handling
- Options trading strategies (Momentum and Volatility Breakout)
- Order management (simulated buy/sell orders)
- Market data logging with price change tracking
- Trade history tracking and performance summary

## Project Structure

```
├── auth.py              # Zerodha authentication module
├── strategy.py          # Options trading strategies
├── order.py             # Order management and execution
├── data_logger.py       # Market data logging
├── main.py              # Main application entry point
├── .env                 # API credentials (create from .env.example)
├── .env.example         # Example environment variables
├── request_token.txt    # For storing request token
├── access_token.txt     # For storing access token
├── logs/                # Market data logs
└── trades/              # Trade history logs
```

## Setup

1. Clone the repository
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and update with your Zerodha API credentials:
   ```
   API_KEY=your_api_key_here
   API_SECRET=your_api_secret_here
   ```

## Usage

1. Run the main application:
   ```
   python main.py
   ```
2. Follow the authentication process:
   - The system will provide a login URL
   - Visit the URL and log in to your Zerodha account
   - Copy the request token from the redirect URL
   - Save the request token to `request_token.txt`
3. Choose a trading strategy and session duration
4. View trading summary after the session

## Modules

### Authentication (auth.py)

Handles Zerodha authentication, token generation, and API client initialization.

```python
from auth import ZerodhaAuth

auth = ZerodhaAuth()
login_url = auth.get_login_url()
kite = auth.get_kite()
```

### Strategy (strategy.py)

Implements options trading strategies:

1. Momentum Strategy - Based on SMA crossovers
2. Volatility Breakout Strategy - Based on Bollinger Bands

```python
from strategy import OptionsStrategy

strategy = OptionsStrategy(kite)
signal = strategy.momentum_strategy("NIFTY")
```

### Order Management (order.py)

Handles order execution, position tracking, and trade logging.

```python
from order import OrderManager

order_manager = OrderManager(kite)
buy_order = order_manager.place_buy_order("NIFTY22JUN17500CE")
sell_order = order_manager.place_sell_order("NIFTY22JUN17500CE", buy_order)
```

### Data Logging (data_logger.py)

Logs market data with price changes and direction.

```python
from data_logger import DataLogger

data_logger = DataLogger()
log_file = data_logger.create_log_file("NIFTY22JUN17500CE")
data_logger.log_price("NIFTY22JUN17500CE", 250.5)
```

## Extending the System

### Adding New Strategies

To add a new strategy, extend the `OptionsStrategy` class in `strategy.py`:

```python
def my_custom_strategy(self, underlying_symbol):
    # Implement your strategy logic here
    # Return signal with recommended option
```

Then update the `run_trading_session` method in `main.py` to include your strategy.

### Implementing Real Order Execution

The current system simulates order execution. To implement real orders:

1. Modify the `place_buy_order` and `place_sell_order` methods in `order.py`
2. Use the Kite API's order placement methods

## Disclaimer

This system is for educational purposes only. Trading in financial markets involves risk. Always test thoroughly before using with real money.

## License

MIT