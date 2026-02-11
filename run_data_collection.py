#!/usr/bin/env python
"""Main script to collect and integrate load and weather data."""

import sys
import os
from datetime import datetime, timedelta

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.data.collectors import collect_and_integrate_data
from src.utils.config import OUTPUT_FILE, DEFAULT_REGION


def main():
    """Run data collection and integration."""
    try:
        # Collect data for the last 30 days
        unified_data = collect_and_integrate_data(
            market=DEFAULT_REGION,
            latitude=34.05,  # Fallback if region locations are not configured
            longitude=-118.24,
            days_back=30,
            output_file=OUTPUT_FILE,
            region=DEFAULT_REGION
        )
        
        print("\n📊 Data Collection Complete!")
        print(f"\nDataFrame Shape: {unified_data.shape}")
        print(f"\nColumns in unified dataset:")
        for i, col in enumerate(unified_data.columns, 1):
            print(f"  {i:2d}. {col}")
        
        print(f"\n✓ Data saved to: {OUTPUT_FILE}")
        
        return unified_data
        
    except Exception as e:
        print(f"\n❌ Error during data collection: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
