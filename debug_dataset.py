import pandas as pd
import numpy as np

# Check the model_ready_dataset
df = pd.read_csv('model/model_ready_dataset.csv')
print("=" * 80)
print("MODEL_READY_DATASET.CSV STRUCTURE")
print("=" * 80)
print(f"\nShape: {df.shape}")
print(f"\nColumns ({len(df.columns)}):")
print(list(df.columns))
print(f"\nFirst row:")
print(df.iloc[0])
print(f"\nDate range: {df['date'].min()} to {df['date'].max()}")
print(f"Meal types: {df['meal_type'].unique()}")
print(f"\nDates available:")
print(sorted(df['date'].unique())[:10])
print("\n" + "=" * 80)
