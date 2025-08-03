import logging
import pandas as pd
from datetime import datetime

# Import our modules
from auth import ZerodhaAuth
from strategy import OptionsStrategy
from order import OrderManager
from data_logger import DataLogger

# Configure logging
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_authentication():
    """Test the authentication module"""
    print("\n===== Testing Authentication =====")
    
    auth = ZerodhaAuth()
    login_url = auth.get_login_url()
    
    print(f"Login URL: {login_url}")
    print(f"Request Token File: {auth.request_token_file}")
    print(f"Access Token File: {auth.access_token_file}")
    
    choice = input("\nDo you want to proceed with authentication? (y/n): ")
    if choice.lower() != 'y':
        return None
    
    print(f"\nPlease visit this URL to login: {login_url}")
    print(f"After login, save the request token to {auth.request_token_file}")
    
    input("\nPress Enter after saving the request token...")
    
    kite = auth.get_kite()
    if kite:
        try:
            profile = kite.profile()
            print(f"\nAuthentication successful! Logged in as: {profile['user_name']}")
            return kite
        except Exception as e:
            logger.error(f"Error fetching profile: {str(e)}")
            print(f"\nError fetching profile: {str(e)}")
            return None
    else:
        print("\nAuthentication failed!")
        return None

def test_strategy(kite):
    """Test the strategy module"""
    if not kite:
        print("\nCannot test strategy without authentication.")
        return
    
    print("\n===== Testing Strategy =====")
    
    strategy = OptionsStrategy(kite)
    
    # Test with a sample symbol
    symbol = input("\nEnter underlying symbol (default: NIFTY): ") or "NIFTY"
    
    print(f"\nTesting Momentum Strategy for {symbol}...")
    result = strategy.momentum_strategy(symbol)
    
    if result:
        print(f"\nMomentum Strategy Signal: {result['signal']}")
        print(f"Recommended Option: {result['tradingsymbol']}")
        print(f"Strike: {result['strike']}")
        print(f"Option Type: {result['option_type']}")
    else:
        print(f"\nNo momentum signal for {symbol}")
    
    print(f"\nTesting Volatility Breakout Strategy for {symbol}...")
    result = strategy.volatility_breakout_strategy(symbol)
    
    if result:
        print(f"\nVolatility Breakout Signal: {result['signal']}")
        print(f"Recommended Option: {result['tradingsymbol']}")
        print(f"Strike: {result['strike']}")
        print(f"Option Type: {result['option_type']}")
        print(f"Current Volatility: {result['volatility']:.2%}")
    else:
        print(f"\nNo volatility breakout signal for {symbol}")

def test_order_management(kite):
    """Test the order management module"""
    if not kite:
        print("\nCannot test order management without authentication.")
        return
    
    print("\n===== Testing Order Management =====")
    
    order_manager = OrderManager(kite)
    
    # Get a sample option symbol
    print("\nFetching a sample option symbol...")
    
    strategy = OptionsStrategy(kite)
    symbol = input("\nEnter underlying symbol (default: NIFTY): ") or "NIFTY"
    
    result = strategy.momentum_strategy(symbol)
    if not result:
        print(f"\nNo signal for {symbol}. Cannot test order management.")
        return
    
    tradingsymbol = result["tradingsymbol"]
    print(f"\nUsing option: {tradingsymbol}")
    
    # Get current price
    ltp = order_manager.get_ltp(tradingsymbol)
    if not ltp:
        print(f"\nCannot get LTP for {tradingsymbol}. Cannot test order management.")
        return
    
    print(f"\nCurrent LTP for {tradingsymbol}: {ltp}")
    
    # Simulate buy order
    print("\nSimulating buy order...")
    buy_order = order_manager.place_buy_order(tradingsymbol)
    
    if not buy_order:
        print(f"\nFailed to place buy order for {tradingsymbol}.")
        return
    
    # Simulate sell order
    print("\nSimulating sell order...")
    sell_order = order_manager.place_sell_order(tradingsymbol, buy_order)
    
    if sell_order:
        print(f"\nTrade completed with margin: {sell_order['margin']}")
    else:
        print(f"\nFailed to place sell order for {tradingsymbol}.")

def test_data_logging():
    """Test the data logging module"""
    print("\n===== Testing Data Logging =====")
    
    data_logger = DataLogger()
    
    # Test with a sample symbol
    symbol = input("\nEnter a symbol for logging (default: NIFTY22JUN17500CE): ") or "NIFTY22JUN17500CE"
    
    # Create log file
    print(f"\nCreating log file for {symbol}...")
    log_file = data_logger.create_log_file(symbol)
    
    if not log_file:
        print(f"\nFailed to create log file for {symbol}.")
        return
    
    print(f"\nLog file created: {log_file}")
    
    # Log some sample prices
    print("\nLogging sample prices...")
    prices = [17500, 17510, 17505, 17515, 17520]
    
    for price in prices:
        success = data_logger.log_price(symbol, price)
        if success:
            print(f"Logged price: {price}")
        else:
            print(f"Failed to log price: {price}")
    
    # Get summary
    print("\nGetting log summary...")
    summary = data_logger.get_log_summary(symbol)
    
    if summary:
        print("\nLog Summary:")
        for key, value in summary.items():
            print(f"{key}: {value}")
    else:
        print("\nFailed to get log summary.")
    
    # Close log
    print("\nClosing log...")
    success = data_logger.close_log(symbol)
    
    if success:
        print(f"\nLog closed for {symbol}.")
    else:
        print(f"\nFailed to close log for {symbol}.")

def main():
    print("\n===== Options Trading System Test =====")
    
    while True:
        print("\n1. Test Authentication")
        print("2. Test Strategy")
        print("3. Test Order Management")
        print("4. Test Data Logging")
        print("5. Run All Tests")
        print("6. Exit")
        
        choice = input("\nEnter your choice (1-6): ")
        
        kite = None
        
        if choice == "1":
            kite = test_authentication()
        elif choice == "2":
            kite = test_authentication()
            test_strategy(kite)
        elif choice == "3":
            kite = test_authentication()
            test_order_management(kite)
        elif choice == "4":
            test_data_logging()
        elif choice == "5":
            kite = test_authentication()
            test_strategy(kite)
            test_order_management(kite)
            test_data_logging()
        elif choice == "6":
            print("\nExiting test script. Goodbye!")
            break
        else:
            print("\nInvalid choice. Please try again.")

if __name__ == "__main__":
    main()