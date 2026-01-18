# scripts/extract_data.py
"""
Script để extract (thu thập) dữ liệu thời tiết từ OpenWeatherMap API
"""

import requests
import json
import time
import logging
from datetime import datetime
import sys
import os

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


def fetch_weather_data(city: str) -> dict:
    """
    Lấy dữ liệu thời tiết cho một thành phố
    
    Args:
        city: Tên thành phố
        
    Returns:
        dict: Dữ liệu thời tiết hoặc None nếu thất bại
    """
    url = f"{config.BASE_URL}?q={city}&appid={config.API_KEY}&units={config.UNITS}"
    
    for attempt in range(config.MAX_RETRIES):
        try:
            logger.info(f"Fetching data for {city} (Attempt {attempt + 1}/{config.MAX_RETRIES})")
            
            response = requests.get(url, timeout=config.REQUEST_TIMEOUT)
            response.raise_for_status()  # Raise exception for bad status codes
            
            data = response.json()
            logger.info(f"✅ Successfully fetched data for {city}")
            return data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Error fetching data for {city}: {str(e)}")
            
            if attempt < config.MAX_RETRIES - 1:
                logger.info(f"Retrying in {config.RETRY_DELAY} seconds...")
                time.sleep(config.RETRY_DELAY)
            else:
                logger.error(f"Failed to fetch data for {city} after {config.MAX_RETRIES} attempts")
                return None
    
    return None


def extract_relevant_fields(raw_data: dict) -> dict:
    """
    Trích xuất các trường quan trọng từ raw data
    
    Args:
        raw_data: Dữ liệu thô từ API
        
    Returns:
        dict: Dữ liệu đã được làm sạch
    """
    try:
        extracted = {
            'city': raw_data['name'],
            'country': raw_data['sys']['country'],
            'timestamp': datetime.now().isoformat(),
            'dt': datetime.fromtimestamp(raw_data['dt']).isoformat(),
            'temperature': raw_data['main']['temp'],
            'feels_like': raw_data['main']['feels_like'],
            'temp_min': raw_data['main']['temp_min'],
            'temp_max': raw_data['main']['temp_max'],
            'pressure': raw_data['main']['pressure'],
            'humidity': raw_data['main']['humidity'],
            'weather_main': raw_data['weather'][0]['main'],
            'weather_description': raw_data['weather'][0]['description'],
            'wind_speed': raw_data['wind']['speed'],
            'wind_deg': raw_data['wind'].get('deg', 0),
            'clouds': raw_data['clouds']['all'],
            'visibility': raw_data.get('visibility', 0),
            'sunrise': datetime.fromtimestamp(raw_data['sys']['sunrise']).isoformat(),
            'sunset': datetime.fromtimestamp(raw_data['sys']['sunset']).isoformat(),
        }
        
        # Rain data (optional)
        if 'rain' in raw_data:
            extracted['rain_1h'] = raw_data['rain'].get('1h', 0)
        else:
            extracted['rain_1h'] = 0
            
        return extracted
        
    except KeyError as e:
        logger.error(f"❌ Missing key in API response: {str(e)}")
        return None


def extract_all_cities() -> list:
    """
    Thu thập dữ liệu cho tất cả các thành phố
    
    Returns:
        list: Danh sách các records đã extract
    """
    all_data = []
    
    logger.info(f"Starting data extraction for {len(config.CITIES)} cities...")
    
    for city in config.CITIES:
        raw_data = fetch_weather_data(city)
        
        if raw_data:
            extracted_data = extract_relevant_fields(raw_data)
            
            if extracted_data:
                all_data.append(extracted_data)
                logger.info(f"✅ Extracted data for {city}")
            else:
                logger.warning(f"⚠️  Failed to extract fields for {city}")
        else:
            logger.warning(f"⚠️  No data received for {city}")
        
        # Delay giữa các requests để tránh rate limit
        time.sleep(1)
    
    logger.info(f"✅ Extraction complete! Collected data for {len(all_data)}/{len(config.CITIES)} cities")
    return all_data


def save_raw_data(data: list, filename: str = None):
    """
    Lưu raw data vào file JSON (backup)
    
    Args:
        data: List of records
        filename: Output filename
    """
    if filename is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = os.path.join(config.DATA_DIR, f"raw_weather_{timestamp}.json")
    
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        logger.info(f"✅ Raw data saved to {filename}")
        return filename
    except Exception as e:
        logger.error(f"❌ Failed to save raw data: {str(e)}")
        return None


if __name__ == "__main__":
    """
    Main execution
    """
    print("=" * 60)
    print("🌦️  WEATHER DATA EXTRACTION")
    print("=" * 60)
    
    # Kiểm tra API key
    if config.API_KEY == "YOUR_API_KEY_HERE":
        print("❌ ERROR: Please update your API key in config.py!")
        sys.exit(1)
    
    # Extract data
    weather_data = extract_all_cities()
    
    if weather_data:
        # Save to JSON file
        output_file = save_raw_data(weather_data)
        
        # Print summary
        print("\n" + "=" * 60)
        print("📊 EXTRACTION SUMMARY")
        print("=" * 60)
        print(f"Total cities: {len(config.CITIES)}")
        print(f"Successful extractions: {len(weather_data)}")
        print(f"Output file: {output_file}")
        print("\n✅ Extraction completed successfully!")
        
        # Print sample data
        print("\n📝 Sample data (first city):")
        print(json.dumps(weather_data[0], indent=2))
    else:
        print("\n❌ No data extracted. Please check logs for errors.")
        sys.exit(1)
