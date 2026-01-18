# scripts/transform_data.py
"""
Script để transform và validate dữ liệu thời tiết
"""

import pandas as pd
import logging
import sys
import os
from datetime import datetime

# Import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

# Setup logging
logging.basicConfig(
    level=config.LOG_LEVEL,
    format=config.LOG_FORMAT,
    handlers=[
        logging.FileHandler(config.LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def load_data_from_json(json_file: str) -> pd.DataFrame:
    """
    Load dữ liệu từ file JSON thành DataFrame
    
    Args:
        json_file: Path to JSON file
        
    Returns:
        pd.DataFrame: DataFrame chứa dữ liệu
    """
    try:
        df = pd.read_json(json_file)
        logger.info(f"✅ Loaded {len(df)} records from {json_file}")
        return df
    except Exception as e:
        logger.error(f"❌ Failed to load JSON: {str(e)}")
        return None


def validate_data_quality(df: pd.DataFrame) -> pd.DataFrame:
    """
    Kiểm tra chất lượng dữ liệu và loại bỏ outliers
    
    Args:
        df: Input DataFrame
        
    Returns:
        pd.DataFrame: Cleaned DataFrame
    """
    initial_count = len(df)
    logger.info(f"Starting data quality validation for {initial_count} records...")
    
    # 1. Kiểm tra missing values
    missing_before = df.isnull().sum().sum()
    if missing_before > 0:
        logger.warning(f"⚠️  Found {missing_before} missing values")
        df = df.dropna()
        logger.info(f"Dropped rows with missing values. Remaining: {len(df)}")
    
    # 2. Kiểm tra nhiệt độ hợp lý
    temp_mask = (df['temperature'] >= config.TEMP_MIN) & (df['temperature'] <= config.TEMP_MAX)
    invalid_temps = (~temp_mask).sum()
    if invalid_temps > 0:
        logger.warning(f"⚠️  Found {invalid_temps} records with invalid temperature")
        df = df[temp_mask]
    
    # 3. Kiểm tra độ ẩm hợp lý
    humidity_mask = (df['humidity'] >= config.HUMIDITY_MIN) & (df['humidity'] <= config.HUMIDITY_MAX)
    invalid_humidity = (~humidity_mask).sum()
    if invalid_humidity > 0:
        logger.warning(f"⚠️  Found {invalid_humidity} records with invalid humidity")
        df = df[humidity_mask]
    
    # 4. Kiểm tra duplicates
    duplicates = df.duplicated(subset=['city', 'timestamp']).sum()
    if duplicates > 0:
        logger.warning(f"⚠️  Found {duplicates} duplicate records")
        df = df.drop_duplicates(subset=['city', 'timestamp'])
    
    removed_count = initial_count - len(df)
    logger.info(f"✅ Validation complete. Removed {removed_count} invalid records")
    
    return df


def add_calculated_fields(df: pd.DataFrame) -> pd.DataFrame:
    """
    Thêm các trường tính toán
    
    Args:
        df: Input DataFrame
        
    Returns:
        pd.DataFrame: DataFrame with new fields
    """
    logger.info("Adding calculated fields...")
    
    # 1. Heat Index (chỉ số nóng bức) - simplified version
    df['heat_index'] = df.apply(
        lambda row: row['temperature'] + 0.5 * (row['humidity'] / 100) * (row['temperature'] - 14.5)
        if row['temperature'] > 27 else row['temperature'],
        axis=1
    )
    
    # 2. Wind chill (chỉ số lạnh do gió) - simplified
    df['wind_chill'] = df.apply(
        lambda row: 13.12 + 0.6215 * row['temperature'] - 11.37 * (row['wind_speed'] ** 0.16) + 
                    0.3965 * row['temperature'] * (row['wind_speed'] ** 0.16)
        if row['temperature'] < 10 and row['wind_speed'] > 4.8 else row['temperature'],
        axis=1
    )
    
    # 3. Comfort category
    def categorize_comfort(temp, humidity):
        if temp < 15:
            return "Cold"
        elif temp > 30:
            return "Hot"
        elif humidity > 70:
            return "Humid"
        else:
            return "Comfortable"
    
    df['comfort_category'] = df.apply(
        lambda row: categorize_comfort(row['temperature'], row['humidity']),
        axis=1
    )
    
    # 4. Time features
    df['timestamp_dt'] = pd.to_datetime(df['timestamp'])
    df['hour'] = df['timestamp_dt'].dt.hour
    df['day_of_week'] = df['timestamp_dt'].dt.day_name()
    df['date'] = df['timestamp_dt'].dt.date
    
    logger.info("✅ Added calculated fields successfully")
    return df


def create_summary_statistics(df: pd.DataFrame) -> dict:
    """
    Tạo thống kê tổng hợp
    
    Args:
        df: Input DataFrame
        
    Returns:
        dict: Summary statistics
    """
    logger.info("Calculating summary statistics...")
    
    summary = {
        'total_records': len(df),
        'cities_count': df['city'].nunique(),
        'date_range': {
            'start': df['timestamp_dt'].min().isoformat(),
            'end': df['timestamp_dt'].max().isoformat()
        },
        'temperature': {
            'mean': round(df['temperature'].mean(), 2),
            'min': round(df['temperature'].min(), 2),
            'max': round(df['temperature'].max(), 2),
            'std': round(df['temperature'].std(), 2)
        },
        'humidity': {
            'mean': round(df['humidity'].mean(), 2),
            'min': round(df['humidity'].min(), 2),
            'max': round(df['humidity'].max(), 2)
        },
        'weather_distribution': df['weather_main'].value_counts().to_dict(),
        'comfort_distribution': df['comfort_category'].value_counts().to_dict()
    }
    
    logger.info("✅ Summary statistics calculated")
    return summary


def transform_data(input_file: str, output_file: str = None) -> pd.DataFrame:
    """
    Main transformation pipeline
    
    Args:
        input_file: Path to input JSON file
        output_file: Path to output CSV file
        
    Returns:
        pd.DataFrame: Transformed data
    """
    # 1. Load data
    df = load_data_from_json(input_file)
    if df is None or len(df) == 0:
        logger.error("❌ No data to transform")
        return None
    
    # 2. Validate quality
    df = validate_data_quality(df)
    
    # 3. Add calculated fields
    df = add_calculated_fields(df)
    
    # 4. Sort by timestamp
    df = df.sort_values('timestamp_dt')
    
    # 5. Save to CSV
    if output_file is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = os.path.join(config.DATA_DIR, f"transformed_weather_{timestamp}.csv")
    
    try:
        df.to_csv(output_file, index=False, encoding='utf-8')
        logger.info(f"✅ Transformed data saved to {output_file}")
    except Exception as e:
        logger.error(f"❌ Failed to save CSV: {str(e)}")
    
    return df


if __name__ == "__main__":
    """
    Main execution
    """
    print("=" * 60)
    print("🔄 WEATHER DATA TRANSFORMATION")
    print("=" * 60)
    
    # Tìm file JSON mới nhất
    import glob
    json_files = glob.glob(os.path.join(config.DATA_DIR, "raw_weather_*.json"))
    
    if not json_files:
        print("❌ No raw data files found! Please run extract_data.py first.")
        sys.exit(1)
    
    # Lấy file mới nhất
    latest_file = max(json_files, key=os.path.getctime)
    print(f"📂 Input file: {latest_file}")
    
    # Transform
    df = transform_data(latest_file)
    
    if df is not None and len(df) > 0:
        # Create summary
        summary = create_summary_statistics(df)
        
        # Print results
        print("\n" + "=" * 60)
        print("📊 TRANSFORMATION SUMMARY")
        print("=" * 60)
        print(f"Total records: {summary['total_records']}")
        print(f"Cities: {summary['cities_count']}")
        print(f"\n🌡️  Temperature Stats:")
        print(f"  Mean: {summary['temperature']['mean']}°C")
        print(f"  Min: {summary['temperature']['min']}°C")
        print(f"  Max: {summary['temperature']['max']}°C")
        print(f"\n💧 Humidity Stats:")
        print(f"  Mean: {summary['humidity']['mean']}%")
        print(f"\n☁️  Weather Distribution:")
        for weather, count in summary['weather_distribution'].items():
            print(f"  {weather}: {count}")
        print("\n✅ Transformation completed successfully!")
        
        # Show sample
        print("\n📝 Sample transformed data (first 3 rows):")
        print(df[['city', 'temperature', 'humidity', 'weather_main', 'comfort_category']].head(3))
    else:
        print("\n❌ Transformation failed. Please check logs.")
        sys.exit(1)
