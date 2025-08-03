import os
import time
import logging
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

class OptionsTrader:
    def __init__(self):
        # Initialize authentication
        self.auth = ZerodhaAuth()
        self.kite = None
        
        # Initialize components (will be set after authentication)
        self.strategy = None
        self.order_manager = None
        self.data_logger = None
        
        # Trading parameters
        self.symbols = ["NIFTY", "BANKNIFTY"]  # Underlying symbols to trade
        self.active_trades = {}  # Track active trades
        
        logger.info("OptionsTrader initialized")
    
    def authenticate(self):
        """Authenticate with Zerodha"""
        try:
            # Get login URL
            login_url = self.auth.get_login_url()
            print(f"\nPlease visit this URL to login: {login_url}")
            print(f"After login, save the request token to {self.auth.request_token_file}")
            
            input("\nPress Enter after saving the request token...")
            
            # Get authenticated Kite client
            self.kite = self.auth.get_kite()
            
            if self.kite:
                # Initialize components
                self.strategy = OptionsStrategy(self.kite)
                self.order_manager = OrderManager(self.kite)
                self.data_logger = DataLogger()
                
                # Test API connection
                try:
                    profile = self.kite.profile()
                    print(f"\nAuthentication successful! Logged in as: {profile['user_name']}")
                    return True
                except Exception as e:
                    logger.error(f"Error fetching profile: {str(e)}")
                    return False
            else:
                print("\nAuthentication failed!")
                return False
                
        except Exception as e:
            logger.error(f"Error in authentication: {str(e)}")
            return False
    
    def run_trading_session(self, strategy_name="momentum", duration_minutes=30):
        """Run a trading session for a specified duration"""
        if not self.kite or not self.strategy or not self.order_manager or not self.data_logger:
            logger.error("Trading components not initialized. Please authenticate first.")
            return False
        
        print(f"\nStarting trading session with {strategy_name} strategy for {duration_minutes} minutes...")
        
        # Calculate end time
        start_time = datetime.now()
        end_time = start_time.replace(second=0, microsecond=0)
        end_time = end_time.replace(minute=end_time.minute + duration_minutes)
        
        try:
            # Main trading loop
            while datetime.now() < end_time:
                for symbol in self.symbols:
                    try:
                        # Get trading signal based on selected strategy
                        signal = None
                        if strategy_name == "momentum":
                            signal = self.strategy.momentum_strategy(symbol)
                        elif strategy_name == "volatility_breakout":
                            signal = self.strategy.volatility_breakout_strategy(symbol)
                        else:
                            logger.warning(f"Unknown strategy: {strategy_name}")
                            continue
                        
                        if not signal:
                            logger.info(f"No signal for {symbol}")
                            continue
                        
                        # Check if we already have an active trade for this symbol
                        if symbol in self.active_trades:
                            # If signal direction changed, close the position
                            if signal["signal"] != self.active_trades[symbol]["signal"]:
                                tradingsymbol = self.active_trades[symbol]["tradingsymbol"]
                                buy_order = self.active_trades[symbol]["buy_order"]
                                
                                # Place sell order
                                sell_order = self.order_manager.place_sell_order(tradingsymbol, buy_order)
                                
                                if sell_order:
                                    print(f"Closed position for {symbol} with margin: {sell_order['margin']}")
                                    # Remove from active trades
                                    del self.active_trades[symbol]
                                    
                                    # Close the log
                                    self.data_logger.close_log(tradingsymbol)
                        
                        # If no active trade or we just closed one, check for new entry
                        if symbol not in self.active_trades and signal:
                            tradingsymbol = signal["tradingsymbol"]
                            
                            # Start logging market data
                            self.data_logger.create_log_file(tradingsymbol)
                            
                            # Get current price
                            ltp = self.order_manager.get_ltp(tradingsymbol)
                            if ltp:
                                # Log the price
                                self.data_logger.log_price(tradingsymbol, ltp)
                                
                                # Place buy order
                                buy_order = self.order_manager.place_buy_order(tradingsymbol)
                                
                                if buy_order:
                                    # Add to active trades
                                    self.active_trades[symbol] = {
                                        "tradingsymbol": tradingsymbol,
                                        "signal": signal["signal"],
                                        "buy_order": buy_order,
                                        "entry_time": datetime.now()
                                    }
                                    
                                    print(f"Opened position for {symbol} with {signal['signal']} signal")
                    
                    except Exception as e:
                        logger.error(f"Error processing {symbol}: {str(e)}")
                
                # Update market data for active trades
                for symbol, trade in list(self.active_trades.items()):
                    try:
                        tradingsymbol = trade["tradingsymbol"]
                        
                        # Get current price
                        ltp = self.order_manager.get_ltp(tradingsymbol)
                        if ltp:
                            # Log the price
                            self.data_logger.log_price(tradingsymbol, ltp)
                            
                            # Check if we should close the position (e.g., time-based exit)
                            time_in_trade = (datetime.now() - trade["entry_time"]).total_seconds() / 60
                            
                            if time_in_trade >= 15:  # Exit after 15 minutes in trade
                                # Place sell order
                                sell_order = self.order_manager.place_sell_order(tradingsymbol, trade["buy_order"])
                                
                                if sell_order:
                                    print(f"Time-based exit for {symbol} with margin: {sell_order['margin']}")
                                    # Remove from active trades
                                    del self.active_trades[symbol]
                                    
                                    # Close the log
                                    self.data_logger.close_log(tradingsymbol)
                    
                    except Exception as e:
                        logger.error(f"Error updating {symbol}: {str(e)}")
                
                # Sleep to avoid excessive API calls
                time.sleep(5)
            
            # Close any remaining positions at the end of the session
            for symbol, trade in list(self.active_trades.items()):
                try:
                    tradingsymbol = trade["tradingsymbol"]
                    buy_order = trade["buy_order"]
                    
                    # Place sell order
                    sell_order = self.order_manager.place_sell_order(tradingsymbol, buy_order)
                    
                    if sell_order:
                        print(f"Session end exit for {symbol} with margin: {sell_order['margin']}")
                        # Close the log
                        self.data_logger.close_log(tradingsymbol)
                
                except Exception as e:
                    logger.error(f"Error closing position for {symbol}: {str(e)}")
            
            # Clear active trades
            self.active_trades = {}
            
            print(f"\nTrading session completed at {datetime.now()}")
            return True
            
        except Exception as e:
            logger.error(f"Error in trading session: {str(e)}")
            return False
    
    def print_trading_summary(self):
        """Print a summary of the trading session"""
        try:
            # Check if trades folder exists
            trades_folder = "trades"
            if not os.path.exists(trades_folder):
                print("No trades recorded yet.")
                return
            
            # Get all trade files
            trade_files = [os.path.join(trades_folder, f) for f in os.listdir(trades_folder) if f.endswith(".csv")]
            
            if not trade_files:
                print("No trade records found.")
                return
            
            # Combine all trade data
            all_trades = pd.DataFrame()
            for file in trade_files:
                try:
                    trades = pd.read_csv(file)
                    all_trades = pd.concat([all_trades, trades], ignore_index=True)
                except Exception as e:
                    logger.error(f"Error reading trade file {file}: {str(e)}")
            
            if all_trades.empty:
                print("No trade data found.")
                return
            
            # Calculate summary statistics
            total_trades = len(all_trades)
            profitable_trades = len(all_trades[all_trades["margin"] > 0])
            losing_trades = len(all_trades[all_trades["margin"] <= 0])
            
            win_rate = profitable_trades / total_trades * 100 if total_trades > 0 else 0
            
            total_profit = all_trades[all_trades["margin"] > 0]["margin"].sum()
            total_loss = abs(all_trades[all_trades["margin"] <= 0]["margin"].sum())
            net_pnl = total_profit - total_loss
            
            # Print summary
            print("\n===== Trading Summary =====")
            print(f"Total Trades: {total_trades}")
            print(f"Profitable Trades: {profitable_trades} ({win_rate:.2f}%)")
            print(f"Losing Trades: {losing_trades} ({100-win_rate:.2f}%)")
            print(f"Total Profit: {total_profit:.2f}")
            print(f"Total Loss: {total_loss:.2f}")
            print(f"Net P&L: {net_pnl:.2f}")
            print("===========================\n")
            
        except Exception as e:
            logger.error(f"Error generating trading summary: {str(e)}")

# Main function
def main():
    # Create .env file if it doesn't exist
    env_file = ".env"
    if not os.path.exists(env_file):
        with open(env_file, "w") as f:
            f.write("API_KEY=your_api_key_here\n")
            f.write("API_SECRET=your_api_secret_here\n")
            f.write("REQUEST_TOKEN_FILE=request_token.txt\n")
            f.write("ACCESS_TOKEN_FILE=access_token.txt\n")
        
        print(f"Created {env_file} file. Please update it with your API credentials.")
        return
    
    # Initialize the options trader
    trader = OptionsTrader()
    
    # Authenticate
    if trader.authenticate():
        # Show menu
        while True:
            print("\n===== Options Trading System =====")
            print("1. Run Momentum Strategy")
            print("2. Run Volatility Breakout Strategy")
            print("3. View Trading Summary")
            print("4. Exit")
            print("=================================")
            
            choice = input("\nEnter your choice (1-4): ")
            
            if choice == "1":
                duration = int(input("Enter session duration in minutes (default 30): ") or "30")
                trader.run_trading_session("momentum", duration)
                trader.print_trading_summary()
            elif choice == "2":
                duration = int(input("Enter session duration in minutes (default 30): ") or "30")
                trader.run_trading_session("volatility_breakout", duration)
                trader.print_trading_summary()
            elif choice == "3":
                trader.print_trading_summary()
            elif choice == "4":
                print("\nExiting Options Trading System. Goodbye!")
                break
            else:
                print("\nInvalid choice. Please try again.")

if __name__ == "__main__":
    main()