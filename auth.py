import os
import time
import logging
from kiteconnect import KiteConnect
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ZerodhaAuth:
    def __init__(self):
        # Load environment variables
        load_dotenv()
        
        # Get API credentials from environment variables
        self.api_key = os.getenv("API_KEY")
        self.api_secret = os.getenv("API_SECRET")
        self.request_token_file = os.getenv("REQUEST_TOKEN_FILE", "request_token.txt")
        self.access_token_file = os.getenv("ACCESS_TOKEN_FILE", "access_token.txt")
        
        if not self.api_key or not self.api_secret:
            logger.error("API credentials not found in environment variables")
            raise ValueError("API credentials not found")
        
        # Initialize KiteConnect client
        self.kite = KiteConnect(api_key=self.api_key)
        logger.info("KiteConnect client initialized")
        
    def get_login_url(self):
        """Generate the login URL for Zerodha authentication"""
        login_url = self.kite.login_url()
        logger.info(f"Login URL generated: {login_url}")
        return login_url
    
    def generate_access_token(self):
        """Generate access token using the request token"""
        try:
            # Check if request token file exists
            if not os.path.exists(self.request_token_file):
                logger.error(f"Request token file not found: {self.request_token_file}")
                print(f"Please visit {self.get_login_url()} and save the request token to {self.request_token_file}")
                return None
            
            # Read request token from file
            with open(self.request_token_file, 'r') as f:
                request_token = f.read().strip()
            
            if not request_token:
                logger.error("Request token is empty")
                return None
            
            # Generate session and access token
            data = self.kite.generate_session(request_token, api_secret=self.api_secret)
            access_token = data["access_token"]
            
            # Save access token to file
            with open(self.access_token_file, 'w') as f:
                f.write(access_token)
            
            logger.info("Access token generated and saved successfully")
            return access_token
            
        except Exception as e:
            logger.error(f"Error generating access token: {str(e)}")
            return None
    
    def get_kite(self):
        """Get authenticated KiteConnect client"""
        try:
            # Check if access token file exists and is not older than a day
            if os.path.exists(self.access_token_file):
                file_modified_time = os.path.getmtime(self.access_token_file)
                current_time = time.time()
                
                # If token is less than a day old, use it
                if (current_time - file_modified_time) < 86400:  # 24 hours in seconds
                    with open(self.access_token_file, 'r') as f:
                        access_token = f.read().strip()
                    
                    if access_token:
                        self.kite.set_access_token(access_token)
                        logger.info("Using existing access token")
                        return self.kite
            
            # Generate new access token if needed
            access_token = self.generate_access_token()
            if access_token:
                self.kite.set_access_token(access_token)
                logger.info("New access token set")
                return self.kite
            else:
                logger.error("Failed to get or generate access token")
                return None
                
        except Exception as e:
            logger.error(f"Error in get_kite: {str(e)}")
            return None

# Example usage
def main():
    auth = ZerodhaAuth()
    login_url = auth.get_login_url()
    print(f"Please visit this URL to login: {login_url}")
    print(f"After login, save the request token to {auth.request_token_file}")
    
    input("Press Enter after saving the request token...")
    
    kite = auth.get_kite()
    if kite:
        print("Authentication successful!")
        # Test API connection
        try:
            profile = kite.profile()
            print(f"Logged in as: {profile['user_name']}")
        except Exception as e:
            print(f"Error fetching profile: {str(e)}")
    else:
        print("Authentication failed!")

if __name__ == "__main__":
    main()