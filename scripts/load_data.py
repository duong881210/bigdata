# scripts/load_data.py
"""
Script để load dữ liệu vào SQLite database
"""

import pandas as pd
import sqlite3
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


def create_database_connection():
    """
    Tạo kết nối đến SQLite database
    
    Returns:
        sqlite3.Connection: Database connection
    """
    try:
        conn = sqlite3.connect(config.DATABASE_PATH)
        logger.info(f"✅ Connected to database: {config.DATABASE_PATH}")
        return conn
    except Exception as e:
        logger.error(f"❌ Failed to connect to database: {str(e)}")
        return None


def create_table_if_not_exists(conn):
    """
    Tạo bảng nếu chưa tồn tại
    
    Args:
        conn: Database connection
    """
    create_table_sql = f"""
    CREATE TABLE IF NOT EXISTS {config.TABLE_NAME} (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        city TEXT NOT NULL,
        country TEXT,
        timestamp TEXT NOT NULL,
        dt TEXT,
        temperature REAL,
        feels_like REAL,
        temp_min REAL,
        temp_max REAL,
        pressure INTEGER,
        humidity INTEGER,
        weather_main TEXT,
        weather_description TEXT,
        wind_speed REAL,
        wind_deg INTEGER,
        clouds INTEGER,
        visibility INTEGER,
        rain_1h REAL,
        sunrise TEXT,
        sunset TEXT,
        heat_index REAL,
        wind_chill REAL,
        comfort_category TEXT,
        hour INTEGER,
        day_of_week TEXT,
        date TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(city, timestamp)
    );
    """
    
    try:
        cursor = conn.cursor()
        cursor.execute(create_table_sql)
        conn.commit()
        logger.info(f"✅ Table '{config.TABLE_NAME}' ready")
    except Exception as e:
        logger.error(f"❌ Failed to create table: {str(e)}")


def load_csv_to_dataframe(csv_file: str) -> pd.DataFrame:
    """
    Load dữ liệu từ CSV file
    
    Args:
        csv_file: Path to CSV file
        
    Returns:
        pd.DataFrame: DataFrame
    """
    try:
        df = pd.read_csv(csv_file)
        logger.info(f"✅ Loaded {len(df)} records from {csv_file}")
        return df
    except Exception as e:
        logger.error(f"❌ Failed to load CSV: {str(e)}")
        return None


def insert_data_to_database(df: pd.DataFrame, conn) -> int:
    """
    Insert dữ liệu vào database (với xử lý duplicates)
    
    Args:
        df: DataFrame chứa dữ liệu
        conn: Database connection
        
    Returns:
        int: Số records đã insert thành công
    """
    if df is None or len(df) == 0:
        logger.warning("⚠️  No data to insert")
        return 0
    
    # Loại bỏ cột timestamp_dt nếu có (không cần lưu vào DB)
    if 'timestamp_dt' in df.columns:
        df = df.drop('timestamp_dt', axis=1)
    
    inserted_count = 0
    duplicate_count = 0
    
    try:
        cursor = conn.cursor()
        
        for _, row in df.iterrows():
            try:
                # Convert row to dict
                row_dict = row.to_dict()
                
                # Tạo SQL INSERT với conflict handling
                columns = ', '.join(row_dict.keys())
                placeholders = ', '.join(['?' for _ in row_dict])
                
                sql = f"""
                INSERT OR IGNORE INTO {config.TABLE_NAME} 
                ({columns}) VALUES ({placeholders})
                """
                
                cursor.execute(sql, list(row_dict.values()))
                
                if cursor.rowcount > 0:
                    inserted_count += 1
                else:
                    duplicate_count += 1
                    
            except Exception as e:
                logger.error(f"❌ Failed to insert row: {str(e)}")
                continue
        
        conn.commit()
        logger.info(f"✅ Inserted {inserted_count} new records (skipped {duplicate_count} duplicates)")
        
        return inserted_count
        
    except Exception as e:
        logger.error(f"❌ Failed to insert data: {str(e)}")
        conn.rollback()
        return 0


def get_database_statistics(conn) -> dict:
    """
    Lấy thống kê từ database
    
    Args:
        conn: Database connection
        
    Returns:
        dict: Statistics
    """
    stats = {}
    
    try:
        cursor = conn.cursor()
        
        # Total records
        cursor.execute(f"SELECT COUNT(*) FROM {config.TABLE_NAME}")
        stats['total_records'] = cursor.fetchone()[0]
        
        # Unique cities
        cursor.execute(f"SELECT COUNT(DISTINCT city) FROM {config.TABLE_NAME}")
        stats['unique_cities'] = cursor.fetchone()[0]
        
        # Date range
        cursor.execute(f"SELECT MIN(date), MAX(date) FROM {config.TABLE_NAME}")
        date_range = cursor.fetchone()
        stats['date_range'] = {
            'start': date_range[0],
            'end': date_range[1]
        }
        
        # Average temperature per city
        cursor.execute(f"""
            SELECT city, ROUND(AVG(temperature), 2) as avg_temp
            FROM {config.TABLE_NAME}
            GROUP BY city
            ORDER BY avg_temp DESC
        """)
        stats['avg_temp_by_city'] = cursor.fetchall()
        
        # Latest records per city
        cursor.execute(f"""
            SELECT city, temperature, humidity, weather_main, timestamp
            FROM {config.TABLE_NAME}
            WHERE timestamp IN (
                SELECT MAX(timestamp)
                FROM {config.TABLE_NAME}
                GROUP BY city
            )
            ORDER BY city
        """)
        stats['latest_records'] = cursor.fetchall()
        
        logger.info("✅ Database statistics retrieved")
        return stats
        
    except Exception as e:
        logger.error(f"❌ Failed to get statistics: {str(e)}")
        return stats


def load_data_pipeline(csv_file: str = None):
    """
    Main loading pipeline
    
    Args:
        csv_file: Path to CSV file (optional, will find latest if not provided)
    """
    # 1. Tìm CSV file nếu không được cung cấp
    if csv_file is None:
        import glob
        csv_files = glob.glob(os.path.join(config.DATA_DIR, "transformed_weather_*.csv"))
        
        if not csv_files:
            logger.error("❌ No transformed CSV files found!")
            return False
        
        csv_file = max(csv_files, key=os.path.getctime)
        logger.info(f"📂 Using latest CSV file: {csv_file}")
    
    # 2. Load CSV
    df = load_csv_to_dataframe(csv_file)
    if df is None:
        return False
    
    # 3. Connect to database
    conn = create_database_connection()
    if conn is None:
        return False
    
    # 4. Create table
    create_table_if_not_exists(conn)
    
    # 5. Insert data
    inserted = insert_data_to_database(df, conn)
    
    # 6. Get statistics
    stats = get_database_statistics(conn)
    
    # 7. Close connection
    conn.close()
    logger.info("✅ Database connection closed")
    
    # Print summary
    print("\n" + "=" * 60)
    print("📊 DATABASE STATISTICS")
    print("=" * 60)
    print(f"Total records in DB: {stats.get('total_records', 0)}")
    print(f"Unique cities: {stats.get('unique_cities', 0)}")
    print(f"Date range: {stats.get('date_range', {}).get('start')} to {stats.get('date_range', {}).get('end')}")
    
    print(f"\n🌡️  Average Temperature by City:")
    for city, temp in stats.get('avg_temp_by_city', []):
        print(f"  {city}: {temp}°C")
    
    print(f"\n📍 Latest Records:")
    for record in stats.get('latest_records', []):
        city, temp, humidity, weather, timestamp = record
        print(f"  {city}: {temp}°C, {humidity}%, {weather} ({timestamp})")
    
    return True


if __name__ == "__main__":
    """
    Main execution
    """
    print("=" * 60)
    print("💾 LOADING DATA TO DATABASE")
    print("=" * 60)
    
    success = load_data_pipeline()
    
    if success:
        print("\n✅ Data loading completed successfully!")
        print(f"📁 Database location: {config.DATABASE_PATH}")
    else:
        print("\n❌ Data loading failed. Please check logs.")
        sys.exit(1)
