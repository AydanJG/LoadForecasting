# Electricity Load Forecasting - Data Collection & Integration

A Python application to collect electricity load data from GridStatus API and weather data from Open-Meteo, with automatic temporal feature engineering.

## Features

- **GridStatus API Integration**: Real-time electricity load data from multiple ISO markets (CAISO, PJM, ERCOT, etc.)
- **Weather Data Collection**: Free weather data from Open-Meteo API (temperature, humidity, cloudcover, precipitation, wind)
- **Temporal Feature Engineering**: 
  - Cyclical encoding of hour, month, and day-of-week (sin/cos transforms)
  - Avoids artificial discontinuities (e.g., 23→0 hours)
  - Binary features for weekends/holidays
- **Unified Dataset**: Automatic merging of load and weather data into a single dataframe
- **Data Export**: CSV output for model training

## Data Features Collected

### Load Data
- `timestamp`: Date and time
- `load_mw`: Electricity demand in megawatts
- `market`: ISO market identifier

### Temporal Features
- `hour`, `day_of_week`, `month`, `day_of_year`
- `is_weekend`: Binary (1 = Sat/Sun, 0 = Weekday)
- `is_holiday`: Binary (TODO: Add holiday detection)
- `hour_sin`, `hour_cos`: Cyclical hour encoding
- `month_sin`, `month_cos`: Cyclical month encoding
- `day_sin`, `day_cos`: Cyclical day-of-week encoding

### Weather Features
- `temperature`: Temperature in °C
- `feels_like_temp`: Temperature adjusted for wind & humidity
- `humidity`: Relative humidity (0-100%)
- `cloudcover`: Cloud coverage (0-100%)
- `precipitation`: Rainfall in mm
- `wind_speed`: Wind speed in m/s

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
cp .env.example .env
```

The GridStatus API key is already configured in `.env.example`.

### 3. Collect Data
```bash
python run_data_collection.py
```

This will:
- Fetch load data from GridStatus (CAISO market, last 30 days)
- Fetch weather data from Open-Meteo (Los Angeles, lat=34.05, lon=-118.24)
- Create temporal features with cyclical encodings
- Merge and save to `data/unified_load_data.csv`

### 4. Analyze Data
```bash
python analyze_data.py
```

Shows dataset statistics, feature correlations, and data quality metrics.

### 5. Visualize Features
```bash
python visualize_features.py
```

Displays temporal feature distributions and cyclical encoding explanations.

## Project Structure

```
LoadForecasting/
├── run_data_collection.py      # Main script to collect & integrate data
├── analyze_data.py             # Dataset analysis and statistics
├── visualize_features.py       # Feature visualization
├── requirements.txt            # Python dependencies
├── .env.example               # Configuration template
│
├── src/
│   ├── api/
│   │   ├── gridstatus_client.py    # GridStatus API wrapper
│   │   └── weather_client.py       # Open-Meteo weather scraper
│   ├── data/
│   │   ├── collectors.py           # Main data collection pipeline
│   │   └── preprocessor.py         # Feature engineering
│   └── utils/
│       └── config.py               # Configuration management
│
└── data/
    └── unified_load_data.csv   # Output unified dataset
```

## Customization

### Change Market
Edit `run_data_collection.py`:
```python
unified_data = collect_and_integrate_data(
    market='PJM',  # Change to PJM, ERCOT, MISO, etc.
    ...
)
```

### Change Location for Weather
```python
unified_data = collect_and_integrate_data(
    latitude=40.7128,   # New York City
    longitude=-74.0060,
    ...
)
```

### Change Data Collection Period
```python
unified_data = collect_and_integrate_data(
    days_back=90,  # Collect 90 days of data instead of 30
    ...
)
```

## Example Usage

### Load and Explore Data
```python
import pandas as pd

df = pd.read_csv('data/unified_load_data.csv')
print(df.head())
print(df.info())
print(df.describe())
```

### Access Features
```python
# Load data
load = df['load_mw']

# Temporal features
hour = df['hour']
is_weekend = df['is_weekend']

# Weather features
temp = df['temperature']
feels_like = df['feels_like_temp']
humidity = df['humidity']

# Cyclical encodings (for ML models)
hour_cycle_sin = df['hour_sin']
hour_cycle_cos = df['hour_cos']
```
