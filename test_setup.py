#!/usr/bin/env python
"""Test script to verify all imports work correctly."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("\n" + "="*60)
print("TESTING PROJECT SETUP")
print("="*60 + "\n")

# Test 1: Configuration
print("✓ Test 1: Configuration")
try:
    from src.utils.config import GRIDSTATUS_API_KEY, DATA_DIR, OUTPUT_FILE
    print(f"  - API Key loaded: {GRIDSTATUS_API_KEY[:20]}...")
    print(f"  - Data directory: {DATA_DIR}")
    print(f"  - Output file: {OUTPUT_FILE}")
except Exception as e:
    print(f"  ✗ Failed: {e}")
    sys.exit(1)

# Test 2: GridStatus API
print("\n✓ Test 2: GridStatus API Client")
try:
    from src.api.gridstatus_client import GridStatusAPI
    api = GridStatusAPI()
    markets = api.get_available_markets()
    print(f"  - Available markets: {markets}")
except Exception as e:
    print(f"  ✗ Failed: {e}")
    sys.exit(1)

# Test 3: Weather Scraper
print("\n✓ Test 3: Weather Scraper")
try:
    from src.api.weather_client import WeatherScraper
    scraper = WeatherScraper()
    print(f"  - Weather scraper ready (Open-Meteo API)")
except Exception as e:
    print(f"  ✗ Failed: {e}")
    sys.exit(1)

# Test 4: Feature Engineer
print("\n✓ Test 4: Feature Engineering")
try:
    from src.data.preprocessor import FeatureEngineer
    import pandas as pd
    import numpy as np
    
    # Create sample data
    df = pd.DataFrame({
        'timestamp': pd.date_range('2024-01-01', periods=24, freq='H'),
        'load_mw': np.random.uniform(4000, 6000, 24),
        'temperature': np.random.uniform(10, 25, 24),
        'humidity': np.random.uniform(30, 80, 24),
        'cloudcover': np.random.uniform(0, 100, 24)
    })
    
    # Test temporal features
    df_temporal = FeatureEngineer.create_temporal_features(df)
    print(f"  - Temporal features created: {len(df_temporal.columns)} columns")
    
    # Check for cyclical features
    required = ['hour_sin', 'hour_cos', 'month_sin', 'month_cos', 'day_sin', 'day_cos']
    for col in required:
        assert col in df_temporal.columns, f"Missing {col}"
    print(f"  - Cyclical features verified: ✓")
    
    # Test weather processing
    df_weather = FeatureEngineer.process_weather_features(df)
    print(f"  - Weather features processed: ✓")
    
except Exception as e:
    print(f"  ✗ Failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 5: Data Integration
print("\n✓ Test 5: Data Integration Pipeline")
try:
    from src.data.collectors import collect_and_integrate_data
    print(f"  - collect_and_integrate_data function loaded: ✓")
except Exception as e:
    print(f"  ✗ Failed: {e}")
    sys.exit(1)

print("\n" + "="*60)
print("✅ ALL TESTS PASSED!")
print("="*60)
print("\nYour project is ready to use. Run:")
print("  python run_data_collection.py")
print("\nTo collect 30 days of electricity load and weather data.\n")
