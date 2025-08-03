import logging
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class OptionsStrategy:
    def __init__(self, kite):
        self.kite = kite
        logger.info("Options Strategy initialized")
    
    def get_option_chain(self, underlying_symbol, expiry_date=None):
        """Get option chain for a given underlying symbol"""
        try:
            # If no expiry date is provided, get the nearest expiry
            if not expiry_date:
                # This is a simplified approach - in a real system, you'd fetch actual expiry dates
                today = datetime.now().date()
                days_to_thursday = (3 - today.weekday()) % 7
                if days_to_thursday == 0:  # If today is Thursday
                    days_to_thursday = 7
                expiry_date = (today + timedelta(days=days_to_thursday)).strftime("%Y-%m-%d")
            
            # Get instruments for the underlying
            instruments = self.kite.instruments("NFO")
            
            # Filter options for the given underlying and expiry
            options = []
            for instrument in instruments:
                if (instrument["name"] == underlying_symbol and 
                    instrument["expiry"] == expiry_date and
                    instrument["instrument_type"] in ["CE", "PE"]):
                    options.append(instrument)
            
            # Convert to DataFrame for easier analysis
            if options:
                options_df = pd.DataFrame(options)
                logger.info(f"Retrieved {len(options_df)} options for {underlying_symbol}")
                return options_df
            else:
                logger.warning(f"No options found for {underlying_symbol} with expiry {expiry_date}")
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"Error getting option chain: {str(e)}")
            return pd.DataFrame()
    
    def get_historical_data(self, instrument_token, interval="minute", days=5):
        """Get historical data for a given instrument"""
        try:
            to_date = datetime.now()
            from_date = to_date - timedelta(days=days)
            
            data = self.kite.historical_data(
                instrument_token,
                from_date=from_date.strftime("%Y-%m-%d %H:%M:%S"),
                to_date=to_date.strftime("%Y-%m-%d %H:%M:%S"),
                interval=interval
            )
            
            if data:
                df = pd.DataFrame(data)
                logger.info(f"Retrieved {len(df)} historical data points")
                return df
            else:
                logger.warning("No historical data retrieved")
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"Error getting historical data: {str(e)}")
            return pd.DataFrame()
    
    def analyze_iv_percentile(self, options_df):
        """Analyze implied volatility percentile for options"""
        try:
            # This is a simplified approach - in a real system, you'd calculate actual IV
            # Here we're assuming the options_df has an 'iv' column
            if 'last_price' not in options_df.columns:
                logger.warning("Required columns not found in options data")
                return None
            
            # Group by strike price and option type
            grouped = options_df.groupby(['strike', 'instrument_type'])
            
            # Find ATM options (closest to current price)
            if 'last_price' in options_df.columns and len(options_df) > 0:
                current_price = options_df['last_price'].iloc[0]  # This is simplified
                atm_strike = options_df['strike'].iloc[(options_df['strike'] - current_price).abs().argsort()[0]]
                
                # Filter ATM options
                atm_options = options_df[options_df['strike'] == atm_strike]
                
                logger.info(f"ATM strike identified: {atm_strike}")
                return atm_options
            else:
                logger.warning("Cannot identify ATM options")
                return None
                
        except Exception as e:
            logger.error(f"Error analyzing IV percentile: {str(e)}")
            return None
    
    def momentum_strategy(self, underlying_symbol, timeframe="day"):
        """Simple momentum strategy for options"""
        try:
            # Get underlying instrument token
            instruments = self.kite.instruments("NSE")
            underlying_token = None
            
            for instrument in instruments:
                if instrument["tradingsymbol"] == underlying_symbol:
                    underlying_token = instrument["instrument_token"]
                    break
            
            if not underlying_token:
                logger.error(f"Instrument token not found for {underlying_symbol}")
                return None
            
            # Get historical data
            interval = "day" if timeframe == "day" else "minute"
            days = 30 if timeframe == "day" else 5
            
            hist_data = self.get_historical_data(underlying_token, interval, days)
            if hist_data.empty:
                logger.warning("No historical data available for analysis")
                return None
            
            # Calculate simple momentum indicators
            hist_data['sma5'] = hist_data['close'].rolling(window=5).mean()
            hist_data['sma20'] = hist_data['close'].rolling(window=20).mean()
            
            # Get the latest data point
            latest = hist_data.iloc[-1]
            
            # Simple momentum strategy
            if latest['sma5'] > latest['sma20']:
                signal = "bullish"
                option_type = "CE"  # Call option
            else:
                signal = "bearish"
                option_type = "PE"  # Put option
            
            logger.info(f"Momentum strategy signal: {signal}")
            
            # Get option chain
            options = self.get_option_chain(underlying_symbol)
            if options.empty:
                logger.warning("No options available for trading")
                return None
            
            # Filter by option type (CE/PE)
            filtered_options = options[options['instrument_type'] == option_type]
            
            # Find ATM options
            if 'strike' in filtered_options.columns and len(filtered_options) > 0:
                current_price = self.kite.ltp(f"NSE:{underlying_symbol}")[f"NSE:{underlying_symbol}"]["last_price"]
                atm_strike = filtered_options['strike'].iloc[(filtered_options['strike'] - current_price).abs().argsort()[0]]
                
                # Get the ATM option
                atm_option = filtered_options[filtered_options['strike'] == atm_strike].iloc[0]
                
                result = {
                    "signal": signal,
                    "option_type": option_type,
                    "strike": atm_strike,
                    "tradingsymbol": atm_option['tradingsymbol'],
                    "instrument_token": atm_option['instrument_token']
                }
                
                logger.info(f"Strategy recommends: {result}")
                return result
            else:
                logger.warning("Cannot find suitable ATM options")
                return None
                
        except Exception as e:
            logger.error(f"Error in momentum strategy: {str(e)}")
            return None
    
    def volatility_breakout_strategy(self, underlying_symbol, lookback_days=20):
        """Volatility breakout strategy for options"""
        try:
            # Get underlying instrument token
            instruments = self.kite.instruments("NSE")
            underlying_token = None
            
            for instrument in instruments:
                if instrument["tradingsymbol"] == underlying_symbol:
                    underlying_token = instrument["instrument_token"]
                    break
            
            if not underlying_token:
                logger.error(f"Instrument token not found for {underlying_symbol}")
                return None
            
            # Get historical data
            hist_data = self.get_historical_data(underlying_token, "day", lookback_days)
            if hist_data.empty:
                logger.warning("No historical data available for analysis")
                return None
            
            # Calculate volatility (standard deviation of returns)
            hist_data['returns'] = hist_data['close'].pct_change()
            volatility = hist_data['returns'].std() * np.sqrt(252)  # Annualized
            
            # Calculate Bollinger Bands
            hist_data['sma20'] = hist_data['close'].rolling(window=20).mean()
            hist_data['upper_band'] = hist_data['sma20'] + (hist_data['close'].rolling(window=20).std() * 2)
            hist_data['lower_band'] = hist_data['sma20'] - (hist_data['close'].rolling(window=20).std() * 2)
            
            # Get the latest data point
            latest = hist_data.iloc[-1]
            previous = hist_data.iloc[-2]
            
            # Check for breakout
            if latest['close'] > previous['upper_band']:
                signal = "bullish"
                option_type = "CE"  # Call option
            elif latest['close'] < previous['lower_band']:
                signal = "bearish"
                option_type = "PE"  # Put option
            else:
                logger.info("No clear breakout signal")
                return None
            
            logger.info(f"Volatility breakout signal: {signal}")
            
            # Get option chain
            options = self.get_option_chain(underlying_symbol)
            if options.empty:
                logger.warning("No options available for trading")
                return None
            
            # Filter by option type (CE/PE)
            filtered_options = options[options['instrument_type'] == option_type]
            
            # Find ATM options
            if 'strike' in filtered_options.columns and len(filtered_options) > 0:
                current_price = self.kite.ltp(f"NSE:{underlying_symbol}")[f"NSE:{underlying_symbol}"]["last_price"]
                atm_strike = filtered_options['strike'].iloc[(filtered_options['strike'] - current_price).abs().argsort()[0]]
                
                # Get the ATM option
                atm_option = filtered_options[filtered_options['strike'] == atm_strike].iloc[0]
                
                result = {
                    "signal": signal,
                    "option_type": option_type,
                    "strike": atm_strike,
                    "tradingsymbol": atm_option['tradingsymbol'],
                    "instrument_token": atm_option['instrument_token'],
                    "volatility": volatility
                }
                
                logger.info(f"Strategy recommends: {result}")
                return result
            else:
                logger.warning("Cannot find suitable ATM options")
                return None
                
        except Exception as e:
            logger.error(f"Error in volatility breakout strategy: {str(e)}")
            return None

# Example usage
def main():
    from auth import ZerodhaAuth
    
    # Initialize authentication
    auth = ZerodhaAuth()
    kite = auth.get_kite()
    
    if kite:
        # Initialize strategy
        strategy = OptionsStrategy(kite)
        
        # Test momentum strategy
        result = strategy.momentum_strategy("NIFTY")
        if result:
            print(f"Momentum Strategy Signal: {result['signal']}")
            print(f"Recommended Option: {result['tradingsymbol']}")
        
        # Test volatility breakout strategy
        result = strategy.volatility_breakout_strategy("NIFTY")
        if result:
            print(f"Volatility Breakout Signal: {result['signal']}")
            print(f"Recommended Option: {result['tradingsymbol']}")
            print(f"Current Volatility: {result['volatility']:.2%}")
    else:
        print("Authentication failed!")

if __name__ == "__main__":
    main()