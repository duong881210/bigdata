# config.py
"""
File cấu hình cho Weather Data Pipeline Project
"""

import os
from datetime import datetime

# ===== API CONFIGURATION =====
# QUAN TRỌNG: Thay YOUR_API_KEY bằng API key thực của bạn từ OpenWeatherMap
API_KEY = "50d6243072b820fe5ad833e8b27b269e"
BASE_URL = "http://api.openweathermap.org/data/2.5/weather"

# ===== CITIES TO MONITOR =====
# Danh sách các thành phố muốn thu thập dữ liệu
CITIES = [
    "Hanoi",
    "Ho Chi Minh City", 
    "Da Nang",
    "Can Tho"
]

# ===== DATABASE CONFIGURATION =====
DATABASE_PATH = "data/weather_data.db"
TABLE_NAME = "weather_records"

# ===== DIRECTORY PATHS =====
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
LOGS_DIR = os.path.join(BASE_DIR, "logs")

# Tạo folders nếu chưa tồn tại
for directory in [DATA_DIR, OUTPUT_DIR, LOGS_DIR]:
    os.makedirs(directory, exist_ok=True)

# ===== API REQUEST SETTINGS =====
REQUEST_TIMEOUT = 10  # seconds
MAX_RETRIES = 3
RETRY_DELAY = 2  # seconds

# ===== DATA COLLECTION SETTINGS =====
# Units: metric (Celsius), imperial (Fahrenheit), standard (Kelvin)
UNITS = "metric"

# ===== LOGGING CONFIGURATION =====
LOG_FILE = os.path.join(LOGS_DIR, f"weather_pipeline_{datetime.now().strftime('%Y%m%d')}.log")
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_LEVEL = "INFO"

# ===== DATA QUALITY THRESHOLDS =====
# Ngưỡng để kiểm tra data quality
TEMP_MIN = -50  # Celsius
TEMP_MAX = 60   # Celsius
HUMIDITY_MIN = 0
HUMIDITY_MAX = 100

# ===== AIRFLOW CONFIGURATION =====
DEFAULT_ARGS = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
}

# Schedule: Chạy mỗi giờ
SCHEDULE_INTERVAL = '@hourly'  # Hoặc '0 * * * *' cho cron format

# ===== OUTPUT CONFIGURATION =====
CSV_OUTPUT_PATH = os.path.join(OUTPUT_DIR, "weather_data.csv")
CHART_OUTPUT_PATH = os.path.join(OUTPUT_DIR, "weather_analysis.png")

print(f"✅ Config loaded successfully!")
print(f"📁 Data directory: {DATA_DIR}")
print(f"📁 Output directory: {OUTPUT_DIR}")
print(f"🏙️  Monitoring {len(CITIES)} cities")
