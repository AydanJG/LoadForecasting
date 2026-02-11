"""Configuration management."""

import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
GRIDSTATUS_API_KEY = os.getenv('GRIDSTATUS_API_KEY', 'c99f011adb6243499da200104b6c9d81')

# Data Configuration
DATA_DIR = os.getenv('DATA_DIR', './data')
OUTPUT_FILE = os.getenv('OUTPUT_FILE', './data/unified_load_data.csv')

# Region Configuration (locations with weights sum to 1.0 per region)
DEFAULT_REGION = os.getenv('DEFAULT_REGION', 'CAISO')
REGION_LOCATIONS = {
	'CAISO': [
		{'name': 'Los Angeles', 'latitude': 34.05, 'longitude': -118.24, 'weight': 0.40},
		{'name': 'San Francisco', 'latitude': 37.77, 'longitude': -122.42, 'weight': 0.35},
		{'name': 'San Diego', 'latitude': 32.72, 'longitude': -117.16, 'weight': 0.25},
	]
}

# Create data directory if it doesn't exist
os.makedirs(DATA_DIR, exist_ok=True)
