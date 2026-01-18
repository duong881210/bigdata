import sqlite3
import pandas as pd

conn = sqlite3.connect('data/weather_data.db')
df = pd.read_sql('SELECT * FROM weather_records ORDER BY timestamp DESC', conn)
conn.close()

print("=" * 60)
print("📊 DATABASE STATUS")
print("=" * 60)
print(f"Total records: {len(df)}")
print(f"Cities: {df['city'].nunique()}")
print(f"Date range: {df['date'].min()} to {df['date'].max()}")
print(f"\nRecords per city:")
print(df['city'].value_counts())
print("\nLatest 5 records:")
print(df[['city', 'temperature', 'humidity', 'weather_main', 'timestamp']].head())