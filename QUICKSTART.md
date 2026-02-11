# Quick Reference Guide

## Running the Data Pipeline

### Step 1: Collect & Integrate Data
```bash
python run_data_collection.py
```
**Output**: `data/unified_load_data.csv`

### Step 2: Analyze the Dataset
```bash
python analyze_data.py
```
Shows:
- Dataset shape and date range
- All columns with data types
- Statistics for load and weather
- Feature correlations with load

### Step 3: Explore Temporal Features
```bash
python visualize_features.py
```
Shows:
- Distribution by hour, day, month
- Weekend vs weekday breakdown
- Cyclical feature explanations

---

## Adjusting Data Collection

### Different Market
```python
# In run_data_collection.py, change:
collect_and_integrate_data(market='PJM')  # or ERCOT, MISO, etc.
```

### Different Location
```python
# Los Angeles (current)
latitude=34.05, longitude=-118.24

# San Francisco
latitude=37.77, longitude=-122.41

# New York
latitude=40.71, longitude=-74.01

# Chicago
latitude=41.88, longitude=-87.63
```

### Different Time Period
```python
collect_and_integrate_data(days_back=90)  # 90 days instead of 30
```

---

## Data Features in Output

### Load Data
- `load_mw` - Electricity demand (target for forecasting)
- `market` - ISO market code

### Time Features
- `hour` - 0-23
- `day_of_week` - 0-6 (Monday=0)
- `month` - 1-12
- `day_of_year` - 1-365/366
- `is_weekend` - 1 for Sat/Sun, 0 otherwise
- `hour_sin`, `hour_cos` - Cyclical hour encoding
- `month_sin`, `month_cos` - Cyclical month encoding
- `day_sin`, `day_cos` - Cyclical day encoding

### Weather Features
- `temperature` - °C
- `feels_like_temp` - Wind-adjusted temperature (°C)
- `humidity` - 0-100%
- `cloudcover` - 0-100%
- `precipitation` - mm
- `wind_speed` - m/s

---

## Common Analysis Examples

### Load Statistics
```python
import pandas as pd

df = pd.read_csv('data/unified_load_data.csv')

# Mean load by hour
df.groupby('hour')['load_mw'].mean()

# Mean load by day of week
df.groupby('day_of_week')['load_mw'].mean()

# Peak loads
df.nlargest(10, 'load_mw')

# Temperature vs Load correlation
df[['temperature', 'load_mw']].corr()
```

### Filtering Data
```python
# Weekday data only
weekday = df[df['is_weekend'] == 0]

# Summer months (6-8)
summer = df[df['month'].isin([6, 7, 8])]

# Night hours (22:00-06:00)
night = df[(df['hour'] >= 22) | (df['hour'] < 6)]

# High temperature days
hot_days = df[df['temperature'] > 25]
```

---

## Feature Engineering Ideas

### Lagged Features (use for ML)
```python
df['load_lag_1h'] = df['load_mw'].shift(1)
df['load_lag_24h'] = df['load_mw'].shift(24)
df['load_lag_168h'] = df['load_mw'].shift(168)  # 1 week
```

### Rolling Statistics
```python
df['temp_ma_24'] = df['temperature'].rolling(24).mean()
df['temp_std_24'] = df['temperature'].rolling(24).std()
df['load_ma_24'] = df['load_mw'].rolling(24).mean()
```

### Interaction Features
```python
df['temp_humidity'] = df['temperature'] * df['humidity']
df['cloud_precip'] = df['cloudcover'] * df['precipitation']
```

---

## Troubleshooting

**Q: Getting GridStatus API error?**
- A: Check API key in `.env`. It should be: `c99f011adb6243499da200104b6c9d81`

**Q: Weather data missing?**
- A: Check latitude/longitude are valid. Open-Meteo works worldwide.

**Q: Different number of records for load vs weather?**
- A: They're merged on timestamp. Some hours might have missing data.

**Q: Want to add more features?**
- A: Edit `src/data/preprocessor.py` in `FeatureEngineer.create_temporal_features()`

---

## File Locations

- Data input: `src/api/` (GridStatus, Weather APIs)
- Data processing: `src/data/` (collectors, preprocessor)
- Configuration: `src/utils/config.py`
- Output file: `data/unified_load_data.csv`

---

## Next: Using Data for ML Models

Once you have the unified CSV:

```python
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor

df = pd.read_csv('data/unified_load_data.csv')

# Select features (exclude timestamp and market)
features = ['hour', 'day_of_week', 'month', 'is_weekend',
            'temperature', 'humidity', 'cloudcover', 'hour_sin', 'hour_cos',
            'month_sin', 'month_cos', 'day_sin', 'day_cos']

X = df[features]
y = df['load_mw']

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

# Train model
model = RandomForestRegressor()
model.fit(X_train, y_train)

# Evaluate
score = model.score(X_test, y_test)
print(f"R² Score: {score:.4f}")
```

Happy forecasting! 🚀
