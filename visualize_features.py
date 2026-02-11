#!/usr/bin/env python
"""Script to visualize temporal features and feature correlations."""

import pandas as pd
import numpy as np
import sys
import os
import matplotlib.pyplot as plt
import seaborn as sns

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.utils.config import OUTPUT_FILE, DATA_DIR


def visualize_temporal_features():
    """Display temporal features including cyclical encodings."""
    if not os.path.exists(OUTPUT_FILE):
        print(f"❌ Data file not found: {OUTPUT_FILE}")
        print("Please run 'python run_data_collection.py' first")
        return
    
    df = pd.read_csv(OUTPUT_FILE)
    
    print(f"\n{'='*70}")
    print("TEMPORAL FEATURE ANALYSIS")
    print(f"{'='*70}\n")
    
    # Basic temporal breakdown
    print("📊 DISTRIBUTION BY HOUR OF DAY:")
    if 'hour' in df.columns:
        hour_dist = df['hour'].value_counts().sort_index()
        for hour, count in hour_dist.items():
            bar_length = int(count / hour_dist.max() * 40)
            print(f"  {hour:02d}:00 {'█' * bar_length} {count:4d} records")
    
    print("\n📊 DISTRIBUTION BY DAY OF WEEK:")
    if 'day_of_week' in df.columns:
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        day_dist = df['day_of_week'].value_counts().sort_index()
        for day_num, count in day_dist.items():
            bar_length = int(count / day_dist.max() * 40)
            print(f"  {days[day_num]:9s} {'█' * bar_length} {count:4d} records")
    
    print("\n📊 DISTRIBUTION BY MONTH:")
    if 'month' in df.columns:
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        month_dist = df['month'].value_counts().sort_index()
        for month_num, count in month_dist.items():
            bar_length = int(count / month_dist.max() * 40)
            print(f"  {months[month_num-1]:3s} {'█' * bar_length} {count:4d} records")
    
    print("\n📊 WEEKEND vs WEEKDAY:")
    if 'is_weekend' in df.columns:
        weekend_dist = df['is_weekend'].value_counts()
        weekday_count = weekend_dist.get(0, 0)
        weekend_count = weekend_dist.get(1, 0)
        print(f"  Weekday (Mon-Fri): {weekday_count:4d} records ({100*weekday_count/(weekday_count+weekend_count):.1f}%)")
        print(f"  Weekend (Sat-Sun): {weekend_count:4d} records ({100*weekend_count/(weekday_count+weekend_count):.1f}%)")
    
    # Cyclical features explanation
    print(f"\n{'─'*70}")
    print("🔄 CYCLICAL TEMPORAL FEATURES EXPLANATION:")
    print(f"{'─'*70}\n")
    
    print("✓ Hour Cyclical: sin(2π*hour/24), cos(2π*hour/24)")
    print("  → Captures daily cycle, avoids disconnect between hours 23→0")
    
    print("\n✓ Month Cyclical: sin(2π*month/12), cos(2π*month/12)")
    print("  → Captures seasonal cycle, avoids disconnect between months 12→1")
    
    print("\n✓ Day-of-Week Cyclical: sin(2π*day/7), cos(2π*day/7)")
    print("  → Captures weekly cycle, smooth Monday→Friday→Sunday transition")
    
    # Sample of cyclical features
    print(f"\n{'─'*70}")
    print("SAMPLE CYCLICAL FEATURE VALUES:")
    print(f"{'─'*70}\n")
    
    sample_df = df.head(24).copy()
    
    if 'hour_sin' in sample_df.columns:
        print("Hour Cyclical Features (first 24 records):")
        print(f"{'Hour':>4s} {'Hour_Sin':>10s} {'Hour_Cos':>10s}")
        print("─" * 30)
        for idx, row in sample_df.iterrows():
            hour = int(row.get('hour', idx))
            h_sin = row.get('hour_sin', np.nan)
            h_cos = row.get('hour_cos', np.nan)
            print(f"{hour:4d} {h_sin:10.4f} {h_cos:10.4f}")
    
    print(f"\n{'='*70}\n")


def plot_feature_correlations():
    """Create correlation plots of key features against load."""
    if not os.path.exists(OUTPUT_FILE):
        print(f"❌ Data file not found: {OUTPUT_FILE}")
        print("Please run 'python run_data_collection.py' first")
        return

    df = pd.read_csv(OUTPUT_FILE)
    if 'load_mw' not in df.columns:
        print("❌ 'load_mw' not found in dataset")
        return

    plots_dir = os.path.join(DATA_DIR, 'plots')
    os.makedirs(plots_dir, exist_ok=True)

    candidate_features = [
        'temperature_weighted_region',
        'temperature',
        'humidity',
        'ssrd',
        'cloudcover',
        'feels_like_temp',
        'wind_speed',
        'precipitation'
    ]
    available_features = [f for f in candidate_features if f in df.columns]

    if not available_features:
        print("❌ No candidate weather features found for correlation plots")
        return

    print(f"\n{'='*70}")
    print("FEATURE CORRELATION PLOTS")
    print(f"{'='*70}\n")

    for feature in available_features:
        corr = df[[feature, 'load_mw']].corr().iloc[0, 1]
        plt.figure(figsize=(7, 5))
        sns.regplot(
            data=df,
            x=feature,
            y='load_mw',
            scatter_kws={'alpha': 0.4, 's': 12},
            line_kws={'color': '#d62728'}
        )
        plt.title(f"Load vs {feature} (corr={corr:.3f})")
        plt.xlabel(feature)
        plt.ylabel('load_mw')
        plt.tight_layout()
        file_name = f"load_vs_{feature}.png"
        output_path = os.path.join(plots_dir, file_name)
        plt.savefig(output_path, dpi=150)
        plt.close()
        print(f"  ✓ Saved: {output_path}")



if __name__ == '__main__':
    visualize_temporal_features()
    plot_feature_correlations()
