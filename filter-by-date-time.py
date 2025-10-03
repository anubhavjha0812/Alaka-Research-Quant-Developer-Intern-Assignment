import pandas as pd
from pathlib import Path
import logging
import sys
from typing import Optional
import re

# Set up basic logging only to console
logging.basicConfig(
    level=logging.INFO,
    format='%(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger()

def validate_date(date_string: str) -> bool:
    """Validate date format YYYY-MM-DD"""
    pattern = r'^\d{4}-\d{2}-\d{2}$'
    return bool(re.match(pattern, date_string))

def validate_time(time_string: str) -> bool:
    """Validate time format HH:MM:SS"""
    if not time_string:  # Empty is valid (means full day)
        return True
    pattern = r'^\d{1,2}:\d{2}:\d{2}$'
    if not re.match(pattern, time_string):
        return False
    try:
        # Handle single digit hours (like 9:35:00)
        hours, minutes, seconds = map(int, time_string.split(':'))
        return 0 <= hours <= 23 and 0 <= minutes <= 59 and 0 <= seconds <= 59
    except ValueError:
        return False

def print_ohlc_data():
    """Main function to print OHLC data for specific date and time."""
    base_path = Path('data/candles/BANKNIFTY')
    input_dir = base_path / '2024-01-10'
    
    parquet_files = list(input_dir.glob('*.parquet.gz'))
    if not parquet_files:
        print("No .parquet.gz files found.")
        return

    # Get user input with validation and clear defaults
    print("\n" + "="*60)
    print("DATA FILTERING - DEFAULTS WILL BE USED IF NO INPUT PROVIDED")
    print("="*60)
    
    # Date input with default
    default_date = "2024-01-10"
    date_prompt = f"Enter target date (YYYY-MM-DD) [default: {default_date}]: "
    target_date = input(date_prompt).strip()
    
    if not target_date:
        target_date = default_date
        print(f"Using default date: {default_date}")
    elif not validate_date(target_date):
        print(f"Invalid date format! Using default: {default_date}")
        target_date = default_date
    
    # Time input with default
    default_time = "09:35:00"
    time_prompt = f"Enter specific time (HH:MM:SS) [default: {default_time}]: "
    specific_time = input(time_prompt).strip()
    
    if not specific_time:
        specific_time = default_time
        print(f"Using default time: {default_time}")
    elif not validate_time(specific_time):
        print(f"Invalid time format! Using default: {default_time}")
        specific_time = default_time
    
    print(f"\nLoading data for: {target_date} at {specific_time}")
    print("="*60)

    timestamp_column = 'date'
    files_with_data = 0
    
    for file_path in parquet_files:
        try:
            df = pd.read_parquet(file_path)
            
            # Convert timestamp and filter by date
            df[timestamp_column] = pd.to_datetime(df[timestamp_column])
            target_date_dt = pd.to_datetime(target_date).date()
            df_filtered = df[df[timestamp_column].dt.date == target_date_dt].copy()
            
            if df_filtered.empty:
                continue

            # Filter by specific time if provided
            if specific_time:
                # Handle single digit hours (like 9:35:00)
                if len(specific_time.split(':')[0]) == 1:
                    specific_time = '0' + specific_time  # Convert 9:35:00 to 09:35:00
                specific_time_dt = pd.to_datetime(specific_time).time()
                df_filtered = df_filtered[df_filtered[timestamp_column].dt.time == specific_time_dt]
                
                if df_filtered.empty:
                    continue

            # Print the data
            files_with_data += 1
            print(f"\nFile: {file_path.name}")
            print("-" * 80)
            print(f"{'Timestamp':<25} {'Open':<10} {'High':<10} {'Low':<10} {'Close':<10}")
            print("-" * 80)
            
            for _, row in df_filtered.iterrows():
                timestamp = row[timestamp_column]
                # Format timestamp as string to avoid formatting issues
                timestamp_str = timestamp.strftime('%Y-%m-%d %H:%M:%S')
                open_price = row['open']
                high = row['high']
                low = row['low']
                close = row['close']
                
                print(f"{timestamp_str:<25} {open_price:<10.2f} {high:<10.2f} {low:<10.2f} {close:<10.2f}")

        except Exception as e:
            print(f"Error processing {file_path.name}: {e}")
    
    if files_with_data == 0:
        print(f"\nNo data found for {target_date} at {specific_time}")
    else:
        print(f"\nFound data in {files_with_data} files")

if __name__ == "__main__":
    print_ohlc_data()