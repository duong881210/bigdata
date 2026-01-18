import requests

API_KEY = "50d6243072b820fe5ad833e8b27b269e"  # Thay bằng key của bạn
CITY = "Hanoi"
URL = f"http://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={API_KEY}&units=metric"

response = requests.get(URL)
print("Status Code:", response.status_code)
print("Response:", response.json())