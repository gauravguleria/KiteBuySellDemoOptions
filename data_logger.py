import os
import logging
import pandas as pd
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DataLogger:
    def __init__(self):
        self.logs_folder = "logs"
        
        # Create logs folder if it doesn't exist
        if not os.path.exists(self.logs_folder):
            os.makedirs(self.logs_folder)
            logger.info(f"Created logs folder: {self.logs_folder}")
        
        self.active_logs = {}  # Dictionary to track active log files
        logger.info("DataLogger initialized")
    
    def create_log_file(self, symbol):
        """Create a new log file for a symbol"""
        try:
            # Generate a unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_file = os.path.join(self.logs_folder, f"{symbol}_{timestamp}.csv")
            
            # Initialize log file with headers
            headers = ["timestamp", "share_name", "share_price", "change_from_last_sec", "up_or_down"]
            pd.DataFrame(columns=headers).to_csv(log_file, index=False)
            
            # Track this log file
            self.active_logs[symbol] = {
                "file_path": log_file,
                "last_price": None,
                "last_update": None
            }
            
            logger.info(f"Created log file for {symbol}: {log_file}")
            return log_file
            
        except Exception as e:
            logger.error(f"Error creating log file for {symbol}: {str(e)}")
            return None
    
    def log_price(self, symbol, price):
        """Log the current price for a symbol"""
        try:
            # Check if we have an active log for this symbol
            if symbol not in self.active_logs:
                log_file = self.create_log_file(symbol)
                if not log_file:
                    return False
            else:
                log_file = self.active_logs[symbol]["file_path"]
            
            # Get the last price
            last_price = self.active_logs[symbol]["last_price"]
            
            # Calculate change and direction
            change = 0
            direction = "same"
            
            if last_price is not None:
                change = price - last_price
                direction = "up" if change > 0 else "down" if change < 0 else "same"
            
            # Prepare data
            timestamp = datetime.now()
            data = {
                "timestamp": timestamp,
                "share_name": symbol,
                "share_price": price,
                "change_from_last_sec": change,
                "up_or_down": direction
            }
            
            # Append to log file
            log_df = pd.read_csv(log_file)
            log_df = pd.concat([log_df, pd.DataFrame([data])], ignore_index=True)
            log_df.to_csv(log_file, index=False)
            
            # Update tracking info
            self.active_logs[symbol]["last_price"] = price
            self.active_logs[symbol]["last_update"] = timestamp
            
            logger.info(f"Logged price for {symbol}: {price}, change: {change}, direction: {direction}")
            return True
            
        except Exception as e:
            logger.error(f"Error logging price for {symbol}: {str(e)}")
            return False
    
    def close_log(self, symbol):
        """Close the log file for a symbol"""
        try:
            if symbol in self.active_logs:
                log_file = self.active_logs[symbol]["file_path"]
                logger.info(f"Closed log file for {symbol}: {log_file}")
                del self.active_logs[symbol]
                return True
            else:
                logger.warning(f"No active log found for {symbol}")
                return False
                
        except Exception as e:
            logger.error(f"Error closing log for {symbol}: {str(e)}")
            return False
    
    def get_log_summary(self, symbol):
        """Get a summary of the logged data for a symbol"""
        try:
            if symbol in self.active_logs:
                log_file = self.active_logs[symbol]["file_path"]
                
                if os.path.exists(log_file):
                    log_df = pd.read_csv(log_file)
                    
                    if not log_df.empty:
                        # Calculate summary statistics
                        summary = {
                            "symbol": symbol,
                            "log_file": log_file,
                            "data_points": len(log_df),
                            "start_time": log_df["timestamp"].iloc[0],
                            "end_time": log_df["timestamp"].iloc[-1],
                            "min_price": log_df["share_price"].min(),
                            "max_price": log_df["share_price"].max(),
                            "avg_price": log_df["share_price"].mean(),
                            "up_count": (log_df["up_or_down"] == "up").sum(),
                            "down_count": (log_df["up_or_down"] == "down").sum(),
                            "same_count": (log_df["up_or_down"] == "same").sum()
                        }
                        
                        logger.info(f"Generated summary for {symbol}")
                        return summary
                    else:
                        logger.warning(f"Log file for {symbol} is empty")
                        return None
                else:
                    logger.warning(f"Log file for {symbol} not found: {log_file}")
                    return None
            else:
                logger.warning(f"No active log found for {symbol}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting log summary for {symbol}: {str(e)}")
            return None

# Example usage
def main():
    # Initialize data logger
    data_logger = DataLogger()
    
    # Test with a sample symbol
    symbol = "NIFTY22JUN17500CE"
    
    # Create log file
    log_file = data_logger.create_log_file(symbol)
    
    if log_file:
        # Log some sample prices
        prices = [17500, 17510, 17505, 17515, 17520]
        
        for price in prices:
            data_logger.log_price(symbol, price)
        
        # Get summary
        summary = data_logger.get_log_summary(symbol)
        
        if summary:
            print("Log Summary:")
            for key, value in summary.items():
                print(f"{key}: {value}")
        
        # Close log
        data_logger.close_log(symbol)

if __name__ == "__main__":
    main()