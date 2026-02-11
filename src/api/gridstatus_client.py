"""GridStatus API client for collecting electricity load data."""

import gridstatus
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional
from src.utils.config import GRIDSTATUS_API_KEY


class GridStatusAPI:
    """Client for fetching load data from Gridstatus."""
    
    def __init__(self, api_key: str = GRIDSTATUS_API_KEY):
        """
        Initialize GridStatus client.
        
        Args:
            api_key: GridStatus API key
        """
        self.api_key = api_key
        print(f"GridStatus API initialized with key: {api_key[:20]}...")
    
    def fetch_load_data(
        self,
        market: str,
        start_date: datetime,
        end_date: datetime
    ) -> pd.DataFrame:
        """
        Fetch load data from GridStatus.
        
        Args:
            market: Market identifier (e.g., 'CAISO', 'PJM', 'ERCOT')
            start_date: Start date for data collection
            end_date: End date for data collection
            
        Returns:
            DataFrame with columns: timestamp, load_mw, market
        """
        try:
            print(f"Fetching load data for {market} from {start_date} to {end_date}")
            
            # Get the appropriate ISO client
            iso = getattr(gridstatus, market)()
            
            # Fetch load data using date and end parameters
            load_data = iso.get_load(
                date=pd.Timestamp(start_date),
                end=pd.Timestamp(end_date)
            )
            
            # Ensure we have the right columns
            if 'Time' not in load_data.columns and 'time' not in load_data.columns:
                load_data = load_data.reset_index()
            
            # Standardize column names
            load_data.rename(columns={'Time': 'timestamp', 'time': 'timestamp'}, inplace=True)
            
            # If data is in MW, keep it; otherwise convert
            for col in load_data.columns:
                if 'load' in col.lower() or 'demand' in col.lower():
                    load_data.rename(columns={col: 'load_mw'}, inplace=True)
                    break
            
            load_data['market'] = market
            load_data['timestamp'] = pd.to_datetime(load_data['timestamp'])
            
            print(f"Successfully fetched {len(load_data)} load records")
            return load_data[['timestamp', 'load_mw', 'market']]
            
        except Exception as e:
            print(f"Error fetching load data: {str(e)}")
            raise
    
    def get_available_markets(self):
        """Get list of available ISO markets."""
        return ['CAISO', 'PJM', 'ERCOT', 'MISO', 'SPP', 'ISONE', 'NYISO']

