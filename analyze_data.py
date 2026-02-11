#!/usr/bin/env python
"""Script to analyze and explore the unified dataset."""

import pandas as pd
import numpy as np
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.utils.config import OUTPUT_FILE


def analyze_data():
    """Load and analyze the unified dataset."""
    if not os.path.exists(OUTPUT_FILE):
        print(f"❌ Data file not found: {OUTPUT_FILE}")
        print("Please run 'python run_data_collection.py' first")
        return
    
    print(f"\n📖 Loading data from: {OUTPUT_FILE}")
    df = pd.read_csv(OUTPUT_FILE)
    
    print(f"\n{'='*70}")
    print("UNIFIED LOAD FORECASTING DATASET")
    print(f"{'='*70}\n")
    
    # Basic info
    print(f"📊 Dataset Shape: {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"📅 Date Range: {df['timestamp'].min()} to {df['timestamp'].max()}")
    
    # Column breakdown
    print(f"\n{'─'*70}")
    print("COLUMNS AND DATA TYPES:")
    print(f"{'─'*70}")
    
    # Categorize columns
    temporal = []
    load_features = []
    weather_features = []
    
    for col in df.columns:
        if 'timestamp' in col.lower():
            temporal.append(col)
        elif 'load' in col.lower():
            load_features.append(col)
        elif any(w in col.lower() for w in ['temp', 'humidity', 'cloud', 'wind', 'precipitation', 'feels', 'ssrd', 'radiation']):
            weather_features.append(col)
    
    print(f"\n🕐 TEMPORAL FEATURES ({len(temporal)}):")
    for col in temporal:
        print(f"  • {col}: {df[col].dtype}")
    
    print(f"\n⚡ LOAD FEATURES ({len(load_features)}):")
    for col in load_features:
        if col in df.columns:
            print(f"  • {col}: {df[col].dtype} | Range: [{df[col].min():.2f}, {df[col].max():.2f}]")
    
    print(f"\n🌤️  WEATHER FEATURES ({len(weather_features)}):")
    for col in weather_features:
        if col in df.columns:
            print(f"  • {col}: {df[col].dtype} | Range: [{df[col].min():.2f}, {df[col].max():.2f}]")
    
    # Statistics
    print(f"\n{'─'*70}")
    print("KEY STATISTICS:")
    print(f"{'─'*70}\n")
    
    # Load statistics
    if 'load_mw' in df.columns:
        print("⚡ Electricity Load (MW):")
        print(f"  Mean: {df['load_mw'].mean():.2f} MW")
        print(f"  Std:  {df['load_mw'].std():.2f} MW")
        print(f"  Min:  {df['load_mw'].min():.2f} MW")
        print(f"  Max:  {df['load_mw'].max():.2f} MW")
    
    # Temperature statistics
    if 'temperature' in df.columns:
        print("\n🌡️  Temperature (°C):")
        print(f"  Mean: {df['temperature'].mean():.2f}°C")
        print(f"  Std:  {df['temperature'].std():.2f}°C")
        print(f"  Min:  {df['temperature'].min():.2f}°C")
        print(f"  Max:  {df['temperature'].max():.2f}°C")

    if 'temperature_weighted_region' in df.columns:
        print("\n🌡️  Weighted Regional Temperature (°C):")
        print(f"  Mean: {df['temperature_weighted_region'].mean():.2f}°C")
        print(f"  Std:  {df['temperature_weighted_region'].std():.2f}°C")
        print(f"  Min:  {df['temperature_weighted_region'].min():.2f}°C")
        print(f"  Max:  {df['temperature_weighted_region'].max():.2f}°C")

    if 'ssrd' in df.columns:
        print("\n☀️  SSRD / Shortwave Radiation (W/m²):")
        print(f"  Mean: {df['ssrd'].mean():.2f}")
        print(f"  Std:  {df['ssrd'].std():.2f}")
        print(f"  Min:  {df['ssrd'].min():.2f}")
        print(f"  Max:  {df['ssrd'].max():.2f}")
    
    # Missing values
    print(f"\n{'─'*70}")
    print("DATA QUALITY:")
    print(f"{'─'*70}\n")
    
    missing = df.isnull().sum()
    if missing.sum() > 0:
        print("⚠️  Missing Values:")
        for col, count in missing[missing > 0].items():
            print(f"  • {col}: {count} ({100*count/len(df):.1f}%)")
    else:
        print("✓ No missing values!")
    
    # Feature correlation with load
    print(f"\n{'─'*70}")
    print("FEATURE CORRELATION WITH LOAD:")
    print(f"{'─'*70}\n")
    
    if 'load_mw' in df.columns:
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        correlations = df[numeric_cols].corr()['load_mw'].sort_values(ascending=False)
        
        print("Top 10 Most Correlated Features with Load:")
        for i, (col, corr) in enumerate(correlations.head(11).items(), 1):
            if col != 'load_mw':
                print(f"  {i-1:2d}. {col:25s}: {corr:7.4f}")
    
    print(f"\n{'='*70}\n")
    
    return df


if __name__ == '__main__':
    df = analyze_data()
