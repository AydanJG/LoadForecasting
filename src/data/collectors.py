"""Data collection and integration."""

import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, List, Dict
from src.api.gridstatus_client import GridStatusAPI
from src.api.weather_client import WeatherScraper
from src.data.preprocessor import FeatureEngineer
from src.utils.config import REGION_LOCATIONS, DEFAULT_REGION


def collect_and_integrate_data(
    market: str = 'CAISO',
    latitude: float = 34.05,
    longitude: float = -118.24,
    days_back: int = 7,
    output_file: str = './data/unified_load_data.csv',
    region: str = DEFAULT_REGION,
    locations: Optional[List[Dict[str, float]]] = None
) -> pd.DataFrame:
    """
    Collect load data from GridStatus and weather data, then integrate.
    
    Args:
        market: Electricity market (CAISO, PJM, etc.)
        latitude: Latitude for weather data
        longitude: Longitude for weather data
        days_back: Days of historical data to collect
        output_file: Path to save unified CSV
        
    Returns:
        Unified DataFrame with load and features
    """
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days_back)
    
    print(f"\n{'='*60}")
    print(f"Data Collection: {start_date.date()} to {end_date.date()}")
    print(f"{'='*60}\n")
    
    # 1. Collect load data from GridStatus
    print("[1/3] Collecting load data from GridStatus API...")
    gs_api = GridStatusAPI()
    load_data = gs_api.fetch_load_data(market, start_date, end_date)
    print(f"  ✓ Loaded {len(load_data)} records\n")
    
    # 2. Collect weather data
    print(f"[2/3] Collecting weather data from Open-Meteo API...")
    weather_scraper = WeatherScraper()
    resolved_locations = locations or REGION_LOCATIONS.get(region)
    if resolved_locations:
        print(f"  • Using {len(resolved_locations)} locations for region: {region}")
        weather_data = weather_scraper.fetch_weather_data_multi(
            resolved_locations, start_date, end_date, region_name=region
        )
    else:
        weather_data = weather_scraper.fetch_weather_data(
            latitude, longitude, start_date, end_date
        )
    print(f"  ✓ Loaded {len(weather_data)} records\n")
    
    # 3. Process and merge
    print("[3/3] Processing and merging data...")
    
    # Create temporal features
    load_data = FeatureEngineer.create_temporal_features(load_data)
    
    # Process weather features
    weather_data = FeatureEngineer.process_weather_features(weather_data)
    
    # Merge datasets
    unified_data = FeatureEngineer.merge_data(load_data, weather_data)
    
    # Save to CSV
    unified_data.to_csv(output_file, index=False)
    print(f"  ✓ Unified data saved to: {output_file}\n")
    
    print(f"{'='*60}")
    print(f"Summary:")
    print(f"  Total records: {len(unified_data)}")
    print(f"  Columns: {len(unified_data.columns)}")
    print(f"  Date range: {unified_data['timestamp'].min()} to {unified_data['timestamp'].max()}")
    print(f"{'='*60}\n")
    
    return unified_data

