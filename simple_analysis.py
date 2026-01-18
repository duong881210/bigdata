# simple_analysis.py
"""
Script phân tích đơn giản - thay thế Jupyter Notebook
Chạy: python simple_analysis.py
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sqlite3
import os
from datetime import datetime

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette('husl')

print("=" * 60)
print("🌦️  WEATHER DATA ANALYSIS")
print("=" * 60)

# Tạo output folder nếu chưa có
os.makedirs('output', exist_ok=True)

# 1. LOAD DATA
print("\n📊 Loading data from database...")
try:
    conn = sqlite3.connect('data/weather_data.db')
    df = pd.read_sql_query("SELECT * FROM weather_records ORDER BY timestamp DESC", conn)
    conn.close()
    print(f"✅ Loaded {len(df)} records")
except Exception as e:
    print(f"❌ Error loading data: {e}")
    print("\n⚠️  Hãy chạy ETL pipeline trước:")
    print("   python scripts\\extract_data.py")
    print("   python scripts\\transform_data.py")
    print("   python scripts\\load_data.py")
    exit(1)

# 2. BASIC INFO
print("\n" + "=" * 60)
print("📋 BASIC INFORMATION")
print("=" * 60)
print(f"Total records: {len(df)}")
print(f"Cities: {df['city'].nunique()}")
print(f"Date range: {df['date'].min()} to {df['date'].max()}")
print(f"\nColumns: {', '.join(df.columns.tolist())}")

# 3. STATISTICS BY CITY
print("\n" + "=" * 60)
print("🌡️  TEMPERATURE STATISTICS BY CITY")
print("=" * 60)
temp_stats = df.groupby('city')['temperature'].agg(['mean', 'min', 'max', 'std']).round(2)
print(temp_stats)

# 4. WEATHER DISTRIBUTION
print("\n" + "=" * 60)
print("☁️  WEATHER DISTRIBUTION")
print("=" * 60)
weather_dist = df['weather_main'].value_counts()
print(weather_dist)

# 5. COMFORT CATEGORY
print("\n" + "=" * 60)
print("😊 COMFORT CATEGORY DISTRIBUTION")
print("=" * 60)
comfort_dist = df['comfort_category'].value_counts()
print(comfort_dist)

# 6. HOTTEST & COLDEST
print("\n" + "=" * 60)
print("🔥 TEMPERATURE EXTREMES")
print("=" * 60)
avg_temp = df.groupby('city')['temperature'].mean().sort_values(ascending=False)
print(f"🔥 Hottest city: {avg_temp.index[0]} ({avg_temp.values[0]:.2f}°C)")
print(f"❄️  Coldest city: {avg_temp.index[-1]} ({avg_temp.values[-1]:.2f}°C)")

# 7. HUMIDITY
print("\n" + "=" * 60)
print("💧 HUMIDITY STATISTICS")
print("=" * 60)
avg_humidity = df.groupby('city')['humidity'].mean().sort_values(ascending=False)
print(f"💧 Most humid: {avg_humidity.index[0]} ({avg_humidity.values[0]:.2f}%)")
print(f"🏜️  Driest: {avg_humidity.index[-1]} ({avg_humidity.values[-1]:.2f}%)")

# 8. VISUALIZATIONS
print("\n" + "=" * 60)
print("📊 CREATING VISUALIZATIONS")
print("=" * 60)

# Chart 1: Temperature by City
print("Creating chart 1: Temperature by City...")
plt.figure(figsize=(12, 6))
df.boxplot(column='temperature', by='city', grid=True)
plt.suptitle('')
plt.title('🌡️ Temperature Distribution by City', fontsize=14, fontweight='bold')
plt.xlabel('City', fontsize=12)
plt.ylabel('Temperature (°C)', fontsize=12)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('output/01_temperature_by_city.png', dpi=150, bbox_inches='tight')
plt.close()
print("✅ Saved: output/01_temperature_by_city.png")

# Chart 2: Temperature vs Humidity
print("Creating chart 2: Temperature vs Humidity...")
plt.figure(figsize=(12, 6))
for city in df['city'].unique():
    city_data = df[df['city'] == city]
    plt.scatter(city_data['temperature'], city_data['humidity'], 
               label=city, alpha=0.6, s=100)
plt.title('🌡️💧 Temperature vs Humidity', fontsize=14, fontweight='bold')
plt.xlabel('Temperature (°C)', fontsize=12)
plt.ylabel('Humidity (%)', fontsize=12)
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('output/02_temp_vs_humidity.png', dpi=150, bbox_inches='tight')
plt.close()
print("✅ Saved: output/02_temp_vs_humidity.png")

# Chart 3: Weather Distribution
print("Creating chart 3: Weather Distribution...")
plt.figure(figsize=(10, 8))
colors = plt.cm.Pastel1(range(len(weather_dist)))
plt.pie(weather_dist.values, labels=weather_dist.index, autopct='%1.1f%%',
        colors=colors, startangle=90)
plt.title('☁️ Weather Conditions Distribution', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('output/03_weather_distribution.png', dpi=150, bbox_inches='tight')
plt.close()
print("✅ Saved: output/03_weather_distribution.png")

# Chart 4: Average Temperature Bar Chart
print("Creating chart 4: Average Temperature Bar Chart...")
plt.figure(figsize=(10, 6))
avg_temp_sorted = df.groupby('city')['temperature'].mean().sort_values()
colors_bar = ['#ff6b6b' if x == avg_temp_sorted.max() else 
              '#4ecdc4' if x == avg_temp_sorted.min() else 
              '#95e1d3' for x in avg_temp_sorted]
avg_temp_sorted.plot(kind='barh', color=colors_bar)
plt.title('🌡️ Average Temperature by City', fontsize=14, fontweight='bold')
plt.xlabel('Temperature (°C)', fontsize=12)
plt.ylabel('City', fontsize=12)
plt.grid(True, alpha=0.3, axis='x')
plt.tight_layout()
plt.savefig('output/04_avg_temp_bar.png', dpi=150, bbox_inches='tight')
plt.close()
print("✅ Saved: output/04_avg_temp_bar.png")

# 9. EXPORT SUMMARY REPORT
print("\n" + "=" * 60)
print("📝 CREATING SUMMARY REPORT")
print("=" * 60)

report_content = f"""
{'=' * 60}
WEATHER DATA ANALYSIS REPORT
{'=' * 60}
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

DATASET OVERVIEW
{'-' * 60}
Total Records: {len(df)}
Unique Cities: {df['city'].nunique()}
Date Range: {df['date'].min()} to {df['date'].max()}

TEMPERATURE STATISTICS
{'-' * 60}
Overall Average: {df['temperature'].mean():.2f}°C
Overall Min: {df['temperature'].min():.2f}°C
Overall Max: {df['temperature'].max():.2f}°C
Standard Deviation: {df['temperature'].std():.2f}°C

TEMPERATURE BY CITY
{'-' * 60}
{temp_stats.to_string()}

HUMIDITY STATISTICS
{'-' * 60}
Overall Average: {df['humidity'].mean():.2f}%
Overall Min: {df['humidity'].min():.2f}%
Overall Max: {df['humidity'].max():.2f}%

WEATHER DISTRIBUTION
{'-' * 60}
{weather_dist.to_string()}

COMFORT CATEGORY DISTRIBUTION
{'-' * 60}
{comfort_dist.to_string()}

HIGHLIGHTS
{'-' * 60}
🔥 Hottest City: {avg_temp.index[0]} ({avg_temp.values[0]:.2f}°C)
❄️  Coldest City: {avg_temp.index[-1]} ({avg_temp.values[-1]:.2f}°C)
💧 Most Humid: {avg_humidity.index[0]} ({avg_humidity.values[0]:.2f}%)
🏜️  Driest: {avg_humidity.index[-1]} ({avg_humidity.values[-1]:.2f}%)

CHARTS GENERATED
{'-' * 60}
✅ output/01_temperature_by_city.png
✅ output/02_temp_vs_humidity.png
✅ output/03_weather_distribution.png
✅ output/04_avg_temp_bar.png

{'=' * 60}
END OF REPORT
{'=' * 60}
"""

# Save report
report_file = 'output/ANALYSIS_REPORT.txt'
with open(report_file, 'w', encoding='utf-8') as f:
    f.write(report_content)

print(f"✅ Report saved: {report_file}")

# Export data to CSV
csv_file = f'output/weather_data_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
df.to_csv(csv_file, index=False, encoding='utf-8')
print(f"✅ Data exported: {csv_file}")

# 10. SUMMARY
print("\n" + "=" * 60)
print("🎉 ANALYSIS COMPLETED!")
print("=" * 60)
print("\n📁 Files created in 'output' folder:")
print("   • 01_temperature_by_city.png")
print("   • 02_temp_vs_humidity.png")
print("   • 03_weather_distribution.png")
print("   • 04_avg_temp_bar.png")
print("   • ANALYSIS_REPORT.txt")
print(f"   • {os.path.basename(csv_file)}")
print("\n💡 Tip: Mở các file PNG để xem charts!")
print("=" * 60)