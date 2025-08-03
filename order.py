import os
import logging
import pandas as pd
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class OrderManager:
    def __init__(self, kite):
        self.kite = kite
        self.trades_folder = "trades"
        
        # Create trades folder if it doesn't exist
        if not os.path.exists(self.trades_folder):
            os.makedirs(self.trades_folder)
            logger.info(f"Created trades folder: {self.trades_folder}")
        
        # Initialize trades log file
        self.trades_file = self._get_trades_filename()
        self._initialize_trades_file()
        
        logger.info("OrderManager initialized")
    
    def _get_trades_filename(self):
        """Generate a unique filename for trades log"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return os.path.join(self.trades_folder, f"trades_{timestamp}.csv")
    
    def _initialize_trades_file(self):
        """Initialize the trades log file with headers"""
        if not os.path.exists(self.trades_file):
            headers = ["stock_name", "bought_ltp", "bought_time", "sold_ltp", "sold_time", "margin"]
            pd.DataFrame(columns=headers).to_csv(self.trades_file, index=False)
            logger.info(f"Initialized trades file: {self.trades_file}")
    
    def get_ltp(self, tradingsymbol, exchange="NFO"):
        """Get last traded price for a symbol"""
        try:
            ltp_data = self.kite.ltp(f"{exchange}:{tradingsymbol}")
            ltp = ltp_data[f"{exchange}:{tradingsymbol}"]["last_price"]
            logger.info(f"LTP for {tradingsymbol}: {ltp}")
            return ltp
        except Exception as e:
            logger.error(f"Error getting LTP for {tradingsymbol}: {str(e)}")
            return None
    
    def place_buy_order(self, tradingsymbol, quantity=1, exchange="NFO"):
        """Simulate placing a buy order"""
        try:
            # Get current price
            ltp = self.get_ltp(tradingsymbol, exchange)
            if not ltp:
                logger.error(f"Cannot place buy order for {tradingsymbol}: LTP not available")
                return None
            
            # In a real implementation, you would place an actual order
            # For now, we'll just simulate it
            timestamp = datetime.now()
            
            order_details = {
                "tradingsymbol": tradingsymbol,
                "price": ltp,
                "quantity": quantity,
                "transaction_type": "BUY",
                "timestamp": timestamp,
                "status": "COMPLETE"  # Simulated status
            }
            
            logger.info(f"Buy order placed for {tradingsymbol} at {ltp}")
            print(f"BOUGHT {tradingsymbol} at {ltp} at {timestamp}")
            
            return order_details
            
        except Exception as e:
            logger.error(f"Error placing buy order for {tradingsymbol}: {str(e)}")
            return None
    
    def place_sell_order(self, tradingsymbol, buy_order_details, exchange="NFO"):
        """Simulate placing a sell order"""
        try:
            if not buy_order_details:
                logger.error(f"Cannot place sell order for {tradingsymbol}: Buy order details not available")
                return None
            
            # Get current price
            ltp = self.get_ltp(tradingsymbol, exchange)
            if not ltp:
                logger.error(f"Cannot place sell order for {tradingsymbol}: LTP not available")
                return None
            
            # In a real implementation, you would place an actual order
            # For now, we'll just simulate it
            timestamp = datetime.now()
            
            # Calculate profit/loss
            bought_price = buy_order_details["price"]
            quantity = buy_order_details["quantity"]
            margin = (ltp - bought_price) * quantity
            
            order_details = {
                "tradingsymbol": tradingsymbol,
                "price": ltp,
                "quantity": quantity,
                "transaction_type": "SELL",
                "timestamp": timestamp,
                "status": "COMPLETE",  # Simulated status
                "margin": margin
            }
            
            logger.info(f"Sell order placed for {tradingsymbol} at {ltp}, margin: {margin}")
            print(f"SOLD {tradingsymbol} at {ltp} at {timestamp}, margin: {margin}")
            
            # Log the trade
            self._log_trade(tradingsymbol, bought_price, buy_order_details["timestamp"], 
                          ltp, timestamp, margin)
            
            return order_details
            
        except Exception as e:
            logger.error(f"Error placing sell order for {tradingsymbol}: {str(e)}")
            return None
    
    def _log_trade(self, stock_name, bought_ltp, bought_time, sold_ltp, sold_time, margin):
        """Log a completed trade to the trades file"""
        try:
            trade_data = {
                "stock_name": stock_name,
                "bought_ltp": bought_ltp,
                "bought_time": bought_time,
                "sold_ltp": sold_ltp,
                "sold_time": sold_time,
                "margin": margin
            }
            
            # Append to the trades file
            trades_df = pd.read_csv(self.trades_file)
            trades_df = trades_df.append(trade_data, ignore_index=True)
            trades_df.to_csv(self.trades_file, index=False)
            
            logger.info(f"Trade logged to {self.trades_file}")
            
        except Exception as e:
            logger.error(f"Error logging trade: {str(e)}")
    
    def log_market_data(self, tradingsymbol, exchange="NFO"):
        """Log market data for a symbol"""
        try:
            # Create logs folder if it doesn't exist
            logs_folder = "logs"
            if not os.path.exists(logs_folder):
                os.makedirs(logs_folder)
                logger.info(f"Created logs folder: {logs_folder}")
            
            # Generate a unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_file = os.path.join(logs_folder, f"{tradingsymbol}_{timestamp}.csv")
            
            # Initialize log file with headers
            headers = ["timestamp", "share_name", "share_price", "change_from_last_sec", "up_or_down"]
            pd.DataFrame(columns=headers).to_csv(log_file, index=False)
            
            logger.info(f"Initialized market data log file: {log_file}")
            return log_file
            
        except Exception as e:
            logger.error(f"Error initializing market data log: {str(e)}")
            return None
    
    def update_market_data_log(self, log_file, tradingsymbol, current_price, last_price=None):
        """Update the market data log with current price"""
        try:
            if not os.path.exists(log_file):
                logger.error(f"Log file not found: {log_file}")
                return False
            
            timestamp = datetime.now()
            
            # Calculate change from last price
            change = 0
            up_or_down = "same"
            
            if last_price is not None:
                change = current_price - last_price
                up_or_down = "up" if change > 0 else "down" if change < 0 else "same"
            
            # Prepare data
            data = {
                "timestamp": timestamp,
                "share_name": tradingsymbol,
                "share_price": current_price,
                "change_from_last_sec": change,
                "up_or_down": up_or_down
            }
            
            # Append to log file
            log_df = pd.read_csv(log_file)
            log_df = log_df.append(data, ignore_index=True)
            log_df.to_csv(log_file, index=False)
            
            return True
            
        except Exception as e:
            logger.error(f"Error updating market data log: {str(e)}")
            return False

# Example usage
def main():
    from auth import ZerodhaAuth
    
    # Initialize authentication
    auth = ZerodhaAuth()
    kite = auth.get_kite()
    
    if kite:
        # Initialize order manager
        order_manager = OrderManager(kite)
        
        # Test with a sample option
        tradingsymbol = "NIFTY22JUN17500CE"  # Example option symbol
        
        # Initialize market data log
        log_file = order_manager.log_market_data(tradingsymbol)
        
        if log_file:
            # Get current price
            current_price = order_manager.get_ltp(tradingsymbol)
            if current_price:
                # Update market data log
                order_manager.update_market_data_log(log_file, tradingsymbol, current_price)
                
                # Place a buy order
                buy_order = order_manager.place_buy_order(tradingsymbol)
                
                if buy_order:
                    # Simulate some price change (in a real system, this would be from market data)
                    new_price = current_price * 1.01  # 1% increase
                    
                    # Update market data log with new price
                    order_manager.update_market_data_log(log_file, tradingsymbol, new_price, current_price)
                    
                    # Place a sell order
                    sell_order = order_manager.place_sell_order(tradingsymbol, buy_order)
                    
                    if sell_order:
                        print(f"Trade completed with margin: {sell_order['margin']}")
    else:
        print("Authentication failed!")

if __name__ == "__main__":
    main()