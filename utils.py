import os
import logging
import pandas as pd
from datetime import datetime, time
import config

# Configure logging
logging.basicConfig(level=getattr(logging, config.LOG_LEVEL),
                    format=config.LOG_FORMAT)
logger = logging.getLogger(__name__)

def create_directory(directory):
    """Create a directory if it doesn't exist"""
    if not os.path.exists(directory):
        os.makedirs(directory)
        logger.info(f"Created directory: {directory}")
        return True
    return False

def is_market_open():
    """Check if the market is currently open"""
    now = datetime.now()
    current_time = now.time()
    
    # Market hours: 9:15 AM to 3:30 PM, Monday to Friday
    market_start = time(9, 15)
    market_end = time(15, 30)
    
    # Check if it's a weekday (0 = Monday, 4 = Friday)
    is_weekday = now.weekday() < 5
    
    # Check if current time is within market hours
    is_within_hours = market_start <= current_time <= market_end
    
    return is_weekday and is_within_hours

def get_nearest_expiry():
    """Get the nearest Thursday expiry date"""
    today = datetime.now().date()
    days_to_thursday = (3 - today.weekday()) % 7
    
    # If today is Thursday, get next Thursday
    if days_to_thursday == 0:
        days_to_thursday = 7
    
    expiry_date = today + pd.Timedelta(days=days_to_thursday)
    return expiry_date.strftime("%Y-%m-%d")

def get_atm_strike(current_price, strike_interval=100):
    """Get the At-The-Money strike price"""
    return round(current_price / strike_interval) * strike_interval

def calculate_pnl(buy_price, sell_price, quantity=1):
    """Calculate profit and loss"""
    return (sell_price - buy_price) * quantity

def format_timestamp(timestamp):
    """Format timestamp for display"""
    if isinstance(timestamp, str):
        try:
            timestamp = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            try:
                timestamp = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S.%f")
            except ValueError:
                return timestamp
    
    return timestamp.strftime("%Y-%m-%d %H:%M:%S")

def get_unique_filename(base_name, extension, directory=None):
    """Generate a unique filename with timestamp"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{base_name}_{timestamp}.{extension}"
    
    if directory:
        create_directory(directory)
        filename = os.path.join(directory, filename)
    
    return filename

def load_csv_data(file_path):
    """Load data from a CSV file"""
    try:
        if os.path.exists(file_path):
            return pd.read_csv(file_path)
        else:
            logger.warning(f"File not found: {file_path}")
            return pd.DataFrame()
    except Exception as e:
        logger.error(f"Error loading CSV data from {file_path}: {str(e)}")
        return pd.DataFrame()

def save_csv_data(data, file_path, append=False):
    """Save data to a CSV file"""
    try:
        # Create directory if it doesn't exist
        directory = os.path.dirname(file_path)
        if directory:
            create_directory(directory)
        
        # Convert to DataFrame if it's a dictionary
        if isinstance(data, dict):
            data = pd.DataFrame([data])
        
        # Save to CSV
        if append and os.path.exists(file_path):
            existing_data = pd.read_csv(file_path)
            combined_data = pd.concat([existing_data, data], ignore_index=True)
            combined_data.to_csv(file_path, index=False)
        else:
            data.to_csv(file_path, index=False)
        
        logger.info(f"Data saved to {file_path}")
        return True
    except Exception as e:
        logger.error(f"Error saving CSV data to {file_path}: {str(e)}")
        return False

# Example usage
def main():
    # Test utility functions
    print(f"Is market open: {is_market_open()}")
    print(f"Nearest expiry: {get_nearest_expiry()}")
    print(f"ATM strike for 17345: {get_atm_strike(17345, 50)}")
    print(f"P&L for buy at 100, sell at 110: {calculate_pnl(100, 110)}")
    
    # Test directory creation
    test_dir = "test_dir"
    create_directory(test_dir)
    
    # Test unique filename generation
    unique_file = get_unique_filename("test", "csv", test_dir)
    print(f"Unique filename: {unique_file}")
    
    # Test CSV operations
    test_data = {"col1": [1, 2, 3], "col2": ["a", "b", "c"]}
    test_df = pd.DataFrame(test_data)
    
    save_csv_data(test_df, unique_file)
    loaded_df = load_csv_data(unique_file)
    
    print("\nSaved and loaded data:")
    print(loaded_df)
    
    # Clean up
    os.remove(unique_file)
    os.rmdir(test_dir)

if __name__ == "__main__":
    main()