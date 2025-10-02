# BANKNIFTY Options Data Processor

A Python-based data processing pipeline that downloads BANKNIFTY options data, generates 5-minute candles, and calculates Fibonacci pivot points for trading analysis.

## 📋 Table of Contents

- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Data Download](#data-download)
- [Usage](#usage)
- [Output](#output)
- [Project Structure](#project-structure)
- [Technical Details](#technical-details)
- [Troubleshooting](#troubleshooting)
- [License](#license)

## ✨ Features

- **Automated Data Processing**: Process multiple strike price files in batch
- **5-Minute Candle Generation**: Convert tick/minute data into 5-minute OHLC candles
- **Fibonacci Pivot Points**: Calculate support and resistance levels for all strike prices
- **Robust Error Handling**: Validates data and handles missing columns gracefully
- **Comprehensive Logging**: Dual logging system (console + file) for easy debugging
- **Progress Tracking**: Real-time progress indicators during processing
- **Summary Reports**: Generates CSV summaries of all calculations

## 🔧 Prerequisites

- Python 3.7 or higher
- `s3cmd` tool for data download
- Required Python packages:
  - pandas
  - pyarrow (for reading parquet files)

## 📦 Installation

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd <repository-name>
```

### Step 2: Install Python Dependencies

```bash
pip install pandas pyarrow
```

### Step 3: Install s3cmd

#### For Linux (Ubuntu/Debian):
```bash
sudo apt-get update
sudo apt-get install s3cmd
```

#### For macOS:
```bash
brew install s3cmd
```

#### For Windows:
Download and install from [s3cmd official website](https://s3tools.org/s3cmd)

## 📥 Data Download

### Create Data Directory

```bash
mkdir -p data/candles/BANKNIFTY/2024-01-10
```

### Download BANKNIFTY Data

Run the following command to download options data for January 10, 2024:

```bash
s3cmd sync s3://desiquant/data/candles/BANKNIFTY/2024-01-10/ ./data/candles/BANKNIFTY/2024-01-10/ \
--host="https://cbabd13f6c54798a9ec05df5b8070a6e.r2.cloudflarestorage.com" \
--host-bucket="https://cbabd13f6c54798a9ec05df5b8070a6e.r2.cloudflarestorage.com" \
--access_key="5c8ea9c516abfc78987bc98c70d2868a" \
--secret_key="0cf64f9f0b64f6008cf5efe1529c6772daa7d7d0822f5db42a7c6a1e41b3cadf" \
--region="auto"
```

**Note for Windows users**: Adjust the path separators (`/` to `\`) if needed.

## 🚀 Usage

### Basic Execution

```bash
python process_data.py
```

### Expected Console Output

```
============================================================
Starting processing of 50 files
Input directory: data/candles/BANKNIFTY/2024-01-10
Output directory: data/candles/BANKNIFTY/5min_candles
============================================================

[1/50] Processing: BANKNIFTY_2024-01-10_CE_45000.parquet.gz
  ✓ Saved 5-min candles: BANKNIFTY_2024-01-10_CE_45000_5min.csv

==================================================
Fibonacci Pivot Points for: BANKNIFTY_2024-01-10_CE_45000.parquet.gz
==================================================
Pivot (P):         45250.50
--------------------------------------------------
Resistance 3 (R3): 45800.75
Resistance 2 (R2): 45625.25
Resistance 1 (R1): 45475.00
--------------------------------------------------
Support 1 (S1):    45050.00
Support 2 (S2):    44875.50
Support 3 (S3):    44700.25
==================================================

[2/50] Processing: ...
```

## 📊 Output

### Generated Files

After successful execution, you'll find:

#### 1. 5-Minute Candle Data
**Location**: `data/candles/BANKNIFTY/5min_candles/`

Each strike price gets its own CSV file with columns:
- `date` (timestamp index)
- `open` (first price in 5-min window)
- `high` (maximum price in 5-min window)
- `low` (minimum price in 5-min window)
- `close` (last price in 5-min window)
- `volume` (total volume in 5-min window, if available)

**Example**: `BANKNIFTY_2024-01-10_CE_45000_5min.csv`

#### 2. Fibonacci Pivot Points Summary
**Location**: `data/candles/BANKNIFTY/5min_candles/fibonacci_pivots_summary.csv`

Contains all pivot points for all strike prices with columns:
- `filename` - Original file name
- `pivot` - Pivot point (P)
- `R1`, `R2`, `R3` - Resistance levels
- `S1`, `S2`, `S3` - Support levels
- `day_high`, `day_low`, `day_close` - Daily OHLC values

#### 3. Processing Log
**Location**: `processing.log`

Detailed log file with timestamps for debugging and audit trails.

### Processing Summary

At the end of execution, you'll see a summary:

```
============================================================
PROCESSING SUMMARY
============================================================
Total files found:       50
Successfully processed:  48
Skipped (no data):       2
Failed (errors):         0
============================================================

Output locations:
  • 5-min candles: data/candles/BANKNIFTY/5min_candles
  • Pivot points:  data/candles/BANKNIFTY/5min_candles/fibonacci_pivots_summary.csv
  • Detailed logs: processing.log
============================================================
```

## 📁 Project Structure

```
.
├── README.md
├── process_data.py              # Main processing script
├── processing.log               # Execution log (generated)
├── data/
│   └── candles/
│       └── BANKNIFTY/
│           ├── 2024-01-10/      # Raw downloaded data
│           │   ├── *.parquet.gz
│           └── 5min_candles/    # Generated output
│               ├── *_5min.csv
│               └── fibonacci_pivots_summary.csv
```

## 🔬 Technical Details

### 5-Minute Candle Calculation

For each 5-minute time window:
- **Open**: First price value in the window
- **High**: Maximum price value in the window
- **Low**: Minimum price value in the window
- **Close**: Last price value in the window
- **Volume**: Sum of all volumes in the window

### Fibonacci Pivot Points Formula

Using the entire day's data:

1. **Pivot Point (P)**:
   ```
   P = (High + Low + Close) / 3
   ```

2. **Resistance Levels**:
   ```
   R1 = P + 0.382 × (High - Low)
   R2 = P + 0.618 × (High - Low)
   R3 = P + 1.000 × (High - Low)
   ```

3. **Support Levels**:
   ```
   S1 = P - 0.382 × (High - Low)
   S2 = P - 0.618 × (High - Low)
   S3 = P - 1.000 × (High - Low)
   ```

Where:
- **High**: Maximum price for the entire day
- **Low**: Minimum price for the entire day
- **Close**: Last price of the day

### Data Processing Steps

1. **Load Data**: Read parquet.gz files
2. **Filter Date**: Keep only January 10, 2024 records
3. **Resample**: Convert to 5-minute candles using pandas resample
4. **Aggregate**: Apply OHLC aggregation rules
5. **Calculate Pivots**: Compute Fibonacci levels using daily data
6. **Export**: Save to CSV files

## 🐛 Troubleshooting

### Common Issues

#### 1. No files found error
```
ERROR: No .parquet.gz files found in 'data/candles/BANKNIFTY/2024-01-10'
```
**Solution**: Ensure you've downloaded the data using the s3cmd command.

#### 2. Missing column error
```
ERROR: Missing required column 'date'
```
**Solution**: Verify the parquet files have the expected schema. The script expects columns: `date`, `open`, `high`, `low`, `close`.

#### 3. Empty dataframe after filtering
```
WARNING: Skipping: No data for 2024-01-10
```
**Solution**: This is normal if a file doesn't contain data for the target date. The file will be skipped automatically.

#### 4. Import error for pandas/pyarrow
```
ModuleNotFoundError: No module named 'pandas'
```
**Solution**: Install required packages: `pip install pandas pyarrow`

### Getting Help

If you encounter issues:
1. Check `processing.log` for detailed error messages
2. Verify all prerequisites are installed
3. Ensure data files are downloaded correctly
4. Validate Python version (3.7+)

## 📝 Notes

- The script automatically creates the `5min_candles` output directory
- Files without data for January 10, 2024 are skipped automatically
- The volume column is optional - script handles files with or without it
- All times are preserved as-is from the source data
- Pivot calculations use the last available price as the closing price

## 📄 License

This project is provided as-is for educational and trading analysis purposes.

---

**Author**: [Your Name]  
**Date**: October 2025  
**Version**: 1.0.0