"""Data preprocessing and feature engineering."""

import pandas as pd
import numpy as np
from datetime import datetime


class FeatureEngineer:
    """Create temporal and weather features."""
    
    @staticmethod
    def create_temporal_features(df: pd.DataFrame) -> pd.DataFrame:
        """
        Create temporal features from timestamp.
        
        Args:
            df: DataFrame with 'timestamp' column
            
        Returns:
            DataFrame with temporal features
        """
        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Basic temporal features
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        df['month'] = df['timestamp'].dt.month
        df['day_of_year'] = df['timestamp'].dt.dayofyear
        
        # Binary features
        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
        df['is_holiday'] = 0  # TODO: Add holiday detection
        
        # Cyclical features using sin/cos transformation
        # Hour: avoids disconnect between hours 23 and 0
        df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
        df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)
        
        # Month: avoids disconnect between months 12 and 1
        df['month_sin'] = np.sin(2 * np.pi * df['month'] / 12)
        df['month_cos'] = np.cos(2 * np.pi * df['month'] / 12)
        
        # Day of week: cyclical encoding
        df['day_sin'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
        df['day_cos'] = np.cos(2 * np.pi * df['day_of_week'] / 7)
        
        return df
    
    @staticmethod
    def process_weather_features(df: pd.DataFrame) -> pd.DataFrame:
        """
        Process and validate weather features.
        
        Args:
            df: DataFrame with weather columns
            
        Returns:
            Processed DataFrame
        """
        df = df.copy()
        
        # Ensure critical weather features exist
        critical_features = ['temperature', 'humidity', 'cloudcover', 'ssrd', 'temperature_weighted_region']
        for feature in critical_features:
            if feature not in df.columns:
                print(f"Warning: {feature} not found in weather data")
        
        # Handle missing values
        for col in df.columns:
            if df[col].isnull().any():
                if col in ['temperature', 'temperature_weighted_region', 'humidity', 'precipitation', 'wind_speed', 'ssrd', 'cloudcover']:
                    df[col].fillna(df[col].mean(), inplace=True)
        
        # Ensure values are in reasonable ranges
        if 'temperature' in df.columns:
            df['temperature'] = df['temperature'].clip(-50, 60)

        if 'temperature_weighted_region' in df.columns:
            df['temperature_weighted_region'] = df['temperature_weighted_region'].clip(-50, 60)
        elif 'temperature' in df.columns:
            df['temperature_weighted_region'] = df['temperature']
        
        if 'humidity' in df.columns:
            df['humidity'] = df['humidity'].clip(0, 100)
        
        if 'cloudcover' in df.columns:
            df['cloudcover'] = df['cloudcover'].clip(0, 100)

        if 'ssrd' in df.columns:
            df['ssrd'] = df['ssrd'].clip(lower=0)
        
        return df
    
    @staticmethod
    def merge_data(
        load_df: pd.DataFrame,
        weather_df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Merge load and weather data.
        
        Args:
            load_df: Load data from GridStatus
            weather_df: Weather data
            
        Returns:
            Merged unified DataFrame
        """
        # Ensure timestamps are UTC-based for consistency
        load_df['timestamp'] = pd.to_datetime(load_df['timestamp'], utc=True)
        weather_df['timestamp'] = pd.to_datetime(weather_df['timestamp'], utc=True)
        
        # Sort by timestamp
        load_df = load_df.sort_values('timestamp').reset_index(drop=True)
        weather_df = weather_df.sort_values('timestamp').reset_index(drop=True)
        
        # Merge on timestamp (inner join to keep only matching records)
        merged = pd.merge(
            load_df,
            weather_df,
            on='timestamp',
            how='inner'
        )
        
        print(f"Merged data: {len(merged)} records")
        
        return merged

