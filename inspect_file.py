import pandas as pd
from pathlib import Path
import sys

# Define the path to your data
data_dir = Path('data/candles/BANKNIFTY/2024-01-10')

# Find the first available Parquet file to inspect
try:
    first_file = next(data_dir.glob('*.parquet.gz'))
except StopIteration:
    print(f"❌ Error: No .parquet.gz files found in '{data_dir}'.")
    sys.exit(1)

print(f"--- Inspecting File: {first_file.name} ---\n")

# Read the file
df = pd.read_parquet(first_file)

# Print the column names
print("✅ Columns found:")
print(df.columns)
print("\n---------------------------------------\n")

# Print the first 5 rows to see the data structure
print("✅ First 5 rows of data:")
print(df.head())
print("\n---------------------------------------\n")
print("Look at the output above and identify the column that contains the date and time.")