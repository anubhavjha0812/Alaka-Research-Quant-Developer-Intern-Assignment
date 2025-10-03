import pandas as pd
from pathlib import Path

def compare_closing_prices():
    """Compare two candle closing prices to see if rising or falling."""
    base_path = Path('data/candles/BANKNIFTY')
    input_dir = base_path / '2024-01-10'
    
    parquet_files = list(input_dir.glob('*.parquet.gz'))
    
    # Get user input with defaults
    print("Enter two timestamps to compare closing prices")
    print("Format: YYYY-MM-DD HH:MM:SS")
    
    # Default timestamps
    default_time1 = "2024-01-10 09:30:00"
    default_time2 = "2024-01-10 09:35:00"
    
    timestamp1 = input(f"First timestamp [default: {default_time1}]: ").strip()
    timestamp2 = input(f"Second timestamp [default: {default_time2}]: ").strip()
    
    # Use defaults if empty
    if not timestamp1:
        timestamp1 = default_time1
    if not timestamp2:
        timestamp2 = default_time2
    
    print(f"\nComparing: {timestamp1} → {timestamp2}")
    print("=" * 50)
    
    for file_path in parquet_files:
        try:
            df = pd.read_parquet(file_path)
            df['date'] = pd.to_datetime(df['date'])
            
            # Get closing prices for both timestamps
            close1 = df[df['date'] == timestamp1]['close']
            close2 = df[df['date'] == timestamp2]['close']
            
            if not close1.empty and not close2.empty:
                price1 = close1.iloc[0]
                price2 = close2.iloc[0]
                
                print(f"\n{file_path.name}")
                print(f"  {timestamp1}: {price1:.2f}")
                print(f"  {timestamp2}: {price2:.2f}")
                
                if price2 > price1:
                    print("  📈 RISING (+{:.2f})".format(price2 - price1))
                elif price2 < price1:
                    print("  📉 FALLING (-{:.2f})".format(price1 - price2))
                else:
                    print("  ➡️ UNCHANGED")
                    
        except Exception as e:
            print(f"Error processing {file_path.name}: {e}")

if __name__ == "__main__":
    compare_closing_prices()