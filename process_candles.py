import pandas as pd
from pathlib import Path
import logging
import sys

logger = logging.getLogger()
logger.setLevel(logging.INFO)

file_handler = logging.FileHandler("processing.log")
file_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)

console_handler = logging.StreamHandler(sys.stdout)
console_formatter = logging.Formatter('%(message)s')
console_handler.setFormatter(console_formatter)
logger.addHandler(console_handler)


def calculate_fibonacci_pivots(df: pd.DataFrame, filename: str):
   
    if df.empty:
        logger.warning(f"Cannot calculate pivot points for {filename}: empty dataframe.")
        return None

    try:
        day_high = df['high'].max()
        day_low = df['low'].min()
        day_close = df['close'].iloc[-1]
        
        P = (day_high + day_low + day_close) / 3
        R1 = P + (0.382 * (day_high - day_low))
        R2 = P + (0.618 * (day_high - day_low))
        R3 = P + (1.000 * (day_high - day_low))
        S1 = P - (0.382 * (day_high - day_low))
        S2 = P - (0.618 * (day_high - day_low))
        S3 = P - (1.000 * (day_high - day_low))
        
        logger.info(f"\n{'='*50}")
        logger.info(f"Fibonacci Pivot Points for: {filename}")
        logger.info(f"{'='*50}")
        logger.info(f"Pivot (P):         {P:.2f}")
        logger.info(f"{'-'*50}")
        logger.info(f"Resistance 3 (R3): {R3:.2f}")
        logger.info(f"Resistance 2 (R2): {R2:.2f}")
        logger.info(f"Resistance 1 (R1): {R1:.2f}")
        logger.info(f"{'-'*50}")
        logger.info(f"Support 1 (S1):    {S1:.2f}")
        logger.info(f"Support 2 (S2):    {S2:.2f}")
        logger.info(f"Support 3 (S3):    {S3:.2f}")
        logger.info(f"{'='*50}\n")
        
        return {
            'filename': filename,
            'pivot': P,
            'R1': R1,
            'R2': R2,
            'R3': R3,
            'S1': S1,
            'S2': S2,
            'S3': S3,
            'day_high': day_high,
            'day_low': day_low,
            'day_close': day_close
        }
    except Exception as e:
        logger.error(f"Error calculating pivots for {filename}: {e}")
        return None


def process_financial_data():
    """Main function to process financial data files and calculate pivot points."""
    base_path = Path('data/candles/BANKNIFTY')
    input_dir = base_path / '2024-01-10'
    output_dir = base_path / '5min_candles'
    output_dir.mkdir(parents=True, exist_ok=True)
    
    parquet_files = list(input_dir.glob('*.parquet.gz'))
    if not parquet_files:
        logger.error(f"No .parquet.gz files found in '{input_dir}'.")
        return

    logger.info(f"\n{'='*60}")
    logger.info(f"Starting processing of {len(parquet_files)} files")
    logger.info(f"Input directory: {input_dir}")
    logger.info(f"Output directory: {output_dir}")
    logger.info(f"{'='*60}\n")
    
    timestamp_column = 'date'
    required_columns = ['open', 'high', 'low', 'close']
    
    # Track processing statistics
    successful_files = 0
    failed_files = 0
    skipped_files = 0
    pivot_data = []

    for idx, file_path in enumerate(parquet_files, 1):
        logger.info(f"[{idx}/{len(parquet_files)}] Processing: {file_path.name}")
        
        try:
            df = pd.read_parquet(file_path)
            
            # Validate required columns
            if timestamp_column not in df.columns:
                raise KeyError(f"Missing required column '{timestamp_column}'")
            
            missing_cols = [col for col in required_columns if col not in df.columns]
            if missing_cols:
                raise KeyError(f"Missing required columns: {missing_cols}")

            # Filter for target date
            df[timestamp_column] = pd.to_datetime(df[timestamp_column])

            df_filtered = df[df[timestamp_column].dt.date == pd.to_datetime('2024-01-10').date()].copy()

            if df_filtered.empty:
                logger.warning(f"  ⚠ Skipping: No data for 2024-01-10")
                skipped_files += 1
                continue

            # Create 5-minute candles
            df_filtered.set_index(timestamp_column, inplace=True)
            
            aggregation_rules = {
                'open': 'first',
                'high': 'max',
                'low': 'min',
                'close': 'last'
            }
            
            # Add volume if it exists
            if 'volume' in df_filtered.columns:
                aggregation_rules['volume'] = 'sum'
            
            df_5min = df_filtered.resample('5min').agg(aggregation_rules).dropna()
            
            # Save 5-minute candles
            output_filename = f"{file_path.stem.replace('.parquet', '')}_5min.csv"
            output_file_path = output_dir / output_filename
            df_5min.to_csv(output_file_path)
            logger.info(f"  ✓ Saved 5-min candles: {output_filename}")

            # Calculate Fibonacci pivot points for this file
            pivot_result = calculate_fibonacci_pivots(df_filtered, file_path.name)
            if pivot_result:
                pivot_data.append(pivot_result)
            
            successful_files += 1

        except Exception as e:
            logger.error(f"  ✗ Failed to process {file_path.name}")
            logger.error(f"    Error: {e}")
            failed_files += 1

    # Save all pivot points to a summary CSV
    if pivot_data:
        pivot_df = pd.DataFrame(pivot_data)
        pivot_output_path = output_dir / 'fibonacci_pivots_summary.csv'
        pivot_df.to_csv(pivot_output_path, index=False)
        logger.info(f"\n✓ Fibonacci pivot points saved to: {pivot_output_path}")

    # Print summary
    logger.info(f"\n{'='*60}")
    logger.info("PROCESSING SUMMARY")
    logger.info(f"{'='*60}")
    logger.info(f"Total files found:       {len(parquet_files)}")
    logger.info(f"Successfully processed:  {successful_files}")
    logger.info(f"Skipped (no data):       {skipped_files}")
    logger.info(f"Failed (errors):         {failed_files}")
    logger.info(f"{'='*60}")
    logger.info(f"\nOutput locations:")
    logger.info(f"  • 5-min candles: {output_dir}")
    logger.info(f"  • Pivot points:  {output_dir / 'fibonacci_pivots_summary.csv'}")
    logger.info(f"  • Detailed logs: processing.log")
    logger.info(f"{'='*60}\n")


if __name__ == "__main__":
    process_financial_data()