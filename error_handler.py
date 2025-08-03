import logging
import traceback
import sys
from datetime import datetime
import os

# Configure logging
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ErrorHandler:
    def __init__(self, log_to_file=True, error_log_dir="error_logs"):
        self.log_to_file = log_to_file
        self.error_log_dir = error_log_dir
        
        # Create error log directory if needed
        if log_to_file and not os.path.exists(error_log_dir):
            os.makedirs(error_log_dir)
            logger.info(f"Created error log directory: {error_log_dir}")
    
    def handle_error(self, error, context="", exit_on_error=False):
        """Handle an exception with logging and optional exit"""
        error_type = type(error).__name__
        error_message = str(error)
        stack_trace = traceback.format_exc()
        
        # Log the error
        logger.error(f"Error in {context}: {error_type} - {error_message}")
        logger.error(f"Stack trace: {stack_trace}")
        
        # Log to file if enabled
        if self.log_to_file:
            self._log_to_file(error_type, error_message, stack_trace, context)
        
        # Exit if requested
        if exit_on_error:
            logger.critical("Exiting due to critical error")
            sys.exit(1)
        
        return {
            "error_type": error_type,
            "error_message": error_message,
            "context": context,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    
    def _log_to_file(self, error_type, error_message, stack_trace, context):
        """Log error details to a file"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"error_{timestamp}.log"
            filepath = os.path.join(self.error_log_dir, filename)
            
            with open(filepath, 'w') as f:
                f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Context: {context}\n")
                f.write(f"Error Type: {error_type}\n")
                f.write(f"Error Message: {error_message}\n")
                f.write(f"Stack Trace:\n{stack_trace}\n")
            
            logger.info(f"Error details logged to {filepath}")
            
        except Exception as e:
            logger.error(f"Failed to log error to file: {str(e)}")
    
    def handle_zerodha_error(self, error, context=""):
        """Handle Zerodha API specific errors"""
        error_dict = self.handle_error(error, context)
        
        # Check for specific Zerodha error types
        error_message = str(error).lower()
        
        if "token" in error_message or "session" in error_message or "login" in error_message:
            logger.warning("Authentication error detected. You may need to re-authenticate.")
            error_dict["suggestion"] = "Re-authenticate with Zerodha"
        
        elif "order" in error_message and ("rejected" in error_message or "failed" in error_message):
            logger.warning("Order placement error detected.")
            error_dict["suggestion"] = "Check order parameters and account status"
        
        elif "rate" in error_message and "limit" in error_message:
            logger.warning("Rate limit error detected.")
            error_dict["suggestion"] = "Reduce API call frequency"
        
        elif "market" in error_message and ("closed" in error_message or "open" in error_message):
            logger.warning("Market timing error detected.")
            error_dict["suggestion"] = "Check market hours"
        
        else:
            error_dict["suggestion"] = "Check Zerodha API documentation"
        
        return error_dict

# Example usage
def main():
    # Initialize error handler
    error_handler = ErrorHandler()
    
    # Test with a simple exception
    try:
        # Simulate an error
        result = 10 / 0
    except Exception as e:
        error_info = error_handler.handle_error(e, "division operation")
        print("Error handled:")
        for key, value in error_info.items():
            print(f"{key}: {value}")
    
    # Test with a simulated Zerodha error
    try:
        # Simulate a Zerodha authentication error
        raise Exception("Token expired or invalid. Please login again.")
    except Exception as e:
        error_info = error_handler.handle_zerodha_error(e, "authentication")
        print("\nZerodha error handled:")
        for key, value in error_info.items():
            print(f"{key}: {value}")

if __name__ == "__main__":
    main()