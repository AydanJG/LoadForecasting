"""Weather data scraper using Open-Meteo API (free, no key required)."""

import pandas as pd
import requests
from datetime import datetime
from typing import List, Dict


class WeatherScraper:
    """Scrape weather data from Open-Meteo API (free service)."""
    
    def __init__(self):
        """Initialize weather scraper."""
        self.base_url = "https://archive-api.open-meteo.com/v1/archive"
        print("Weather scraper initialized (Open-Meteo API)")
    
    def fetch_weather_data(
        self,
        latitude: float,
        longitude: float,
        start_date: datetime,
        end_date: datetime
    ) -> pd.DataFrame:
        """
        Fetch historical weather data from Open-Meteo.
        
        Args:
            latitude: Latitude of location
            longitude: Longitude of location
            start_date: Start date
            end_date: End date
            
        Returns:
            DataFrame with weather data
        """
        try:
            print(f"Fetching weather data for ({latitude}, {longitude})")
            
            params = {
                'latitude': latitude,
                'longitude': longitude,
                'start_date': start_date.strftime('%Y-%m-%d'),
                'end_date': end_date.strftime('%Y-%m-%d'),
                'hourly': 'temperature_2m,relative_humidity_2m,cloud_cover,precipitation,wind_speed_10m,shortwave_radiation',
                'timezone': 'UTC'
            }
            
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            data = response.json()
            
            # Parse response
            weather_df = pd.DataFrame({
                'timestamp': pd.to_datetime(data['hourly']['time'], utc=True),
                'temperature': data['hourly']['temperature_2m'],
                'humidity': data['hourly']['relative_humidity_2m'],
                'cloudcover': data['hourly']['cloud_cover'],
                'precipitation': data['hourly']['precipitation'],
                'wind_speed': data['hourly']['wind_speed_10m'],
                'ssrd': data['hourly']['shortwave_radiation'],
            })
            
            # Calculate feels-like temperature (simple approximation)
            weather_df['feels_like_temp'] = self._calculate_feels_like(
                weather_df['temperature'],
                weather_df['humidity'],
                weather_df['wind_speed']
            )
            
            print(f"Successfully fetched {len(weather_df)} weather records")
            return weather_df
            
        except Exception as e:
            print(f"Error fetching weather data: {str(e)}")
            raise

    def fetch_weather_data_multi(
        self,
        locations: List[Dict[str, float]],
        start_date: datetime,
        end_date: datetime,
        region_name: str = 'region'
    ) -> pd.DataFrame:
        """
        Fetch historical weather data for multiple locations and aggregate.

        Args:
            locations: List of dicts with keys: name, latitude, longitude, weight
            start_date: Start date
            end_date: End date
            region_name: Region name for labeling

        Returns:
            Aggregated DataFrame with weighted regional features
        """
        if not locations:
            raise ValueError("locations must be a non-empty list")

        location_frames = []
        for loc in locations:
            loc_name = loc.get('name', 'location')
            lat = loc['latitude']
            lon = loc['longitude']
            weight = float(loc.get('weight', 1.0))
            loc_df = self.fetch_weather_data(lat, lon, start_date, end_date)
            loc_df['location_name'] = loc_name
            loc_df['location_weight'] = weight
            location_frames.append(loc_df)

        all_locations = pd.concat(location_frames, ignore_index=True)
        return self._aggregate_locations(all_locations, region_name)
    
    def _calculate_feels_like(self, temp, humidity, wind_speed):
        """
        Calculate feels-like temperature.
        Simple approximation: accounts for wind chill and heat index.
        """
        import numpy as np
        
        # Wind chill for cold temperatures (F formula converted to C)
        wind_chill = 13.12 + 0.6215 * temp - 11.37 * (wind_speed ** 0.16) + 0.3965 * temp * (wind_speed ** 0.16)
        
        # Heat index for warm temperatures
        c1, c2, c3, c4, c5, c6 = -42.379, 2.04901523, 10.14333127, -0.22475541, -0.00683783, -0.05481717
        heat_index = c1 + c2*temp + c3*humidity + c4*temp*humidity + c5*(temp**2) + c6*(humidity**2)
        
        # Use wind chill for cold, heat index for warm
        feels_like = np.where(temp < 10, wind_chill, np.where(temp > 26, heat_index, temp))
        
        return feels_like

    def _aggregate_locations(self, df: pd.DataFrame, region_name: str) -> pd.DataFrame:
        """Aggregate multiple location weather into a regional weighted dataset."""
        df = df.copy()
        if 'location_weight' not in df.columns:
            df['location_weight'] = 1.0

        numeric_cols = [
            'temperature', 'humidity', 'cloudcover', 'precipitation',
            'wind_speed', 'feels_like_temp', 'ssrd'
        ]
        numeric_cols = [c for c in numeric_cols if c in df.columns]

        def weighted_avg(series, weights):
            weights = weights.reindex(series.index)
            return (series * weights).sum() / weights.sum()

        grouped = df.groupby('timestamp', as_index=False)
        agg_rows = []
        for ts, group in grouped:
            weights = group['location_weight']
            row = {'timestamp': ts}
            for col in numeric_cols:
                row[col] = weighted_avg(group[col], weights)
            row['temperature_weighted_region'] = row.get('temperature')
            row['region'] = region_name
            agg_rows.append(row)

        return pd.DataFrame(agg_rows).sort_values('timestamp').reset_index(drop=True)

    
    def close(self):
        """Close the API session."""
        self.session.close()
        logger.info("Weather client session closed")
