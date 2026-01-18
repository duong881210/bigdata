# 🌦️ Hệ Thống Thu Thập và Phân Tích Dữ Liệu Thời Tiết

**Dự án xây dựng pipeline ETL tự động thu thập, xử lý và phân tích dữ liệu thời tiết từ các thành phố lớn tại Việt Nam**

---

## 📋 Tổng Quan Dự Án

Dự án xây dựng một **hệ thống xử lý dữ liệu hoàn chỉnh** để:
1. ✅ Thu thập dữ liệu thời tiết thời gian thực từ OpenWeatherMap API
2. ✅ Xử lý, kiểm tra và làm sạch dữ liệu
3. ✅ Lưu trữ vào cơ sở dữ liệu SQLite
4. ✅ Phân tích và tạo các biểu đồ trực quan chuyên nghiệp

---

## 🏗️ Kiến Trúc Hệ Thống

```
API Thời Tiết OpenWeatherMap
        ↓
  [THU THẬP DỮ LIỆU]
   (Extract - Trích xuất)
        ↓
   Dữ liệu thô JSON
        ↓
   [XỬ LÝ DỮ LIỆU]
 (Transform - Chuyển đổi)
        ↓
   Dữ liệu đã làm sạch CSV
        ↓
    [LƯU TRỮ]
   (Load - Nạp dữ liệu)
        ↓
  Cơ sở dữ liệu SQLite
        ↓
   [PHÂN TÍCH]
  (Analyze - Phân tích)
        ↓
Biểu đồ + Báo cáo
```

---

## 🚀 Hướng Dẫn Sử Dụng

### 1. Cài Đặt Môi Trường
```bash
# Sao chép dự án
git clone <địa-chỉ-repo-của-bạn>
cd weather-data-pipeline

# Tạo môi trường ảo
python -m venv venv

# Kích hoạt môi trường (Windows)
venv\Scripts\activate

# Cài đặt thư viện
pip install -r requirements.txt
```

### 2. Cấu Hình Khóa API
1. Đăng ký miễn phí tại: https://openweathermap.org/api
2. Lấy API key (khóa API)
3. Mở file `config.py` → Thay `YOUR_API_KEY_HERE` bằng khóa API của bạn

### 3. Chạy Hệ Thống
```bash
# Bước 1: Thu thập dữ liệu từ API
python scripts/extract_data.py

# Bước 2: Xử lý và làm sạch dữ liệu
python scripts/transform_data.py

# Bước 3: Lưu vào cơ sở dữ liệu
python scripts/load_data.py
```

### 4. Phân Tích Dữ Liệu
```bash
# Tạo biểu đồ và báo cáo
python simple_analysis.py
```

**Kết quả:** Các biểu đồ và báo cáo sẽ được lưu trong thư mục `output/`

---

## 📁 Cấu Trúc Dự Án

```
weather-data-pipeline/
├── config.py                    # File cấu hình API và thiết lập
├── requirements.txt             # Danh sách thư viện cần thiết
├── simple_analysis.py           # Script phân tích dữ liệu
│
├── scripts/                     # Các script ETL
│   ├── extract_data.py         # Thu thập dữ liệu từ API
│   ├── transform_data.py       # Xử lý và kiểm tra dữ liệu
│   └── load_data.py            # Lưu vào cơ sở dữ liệu
│
├── data/                        # Thư mục lưu trữ dữ liệu
│   ├── raw_weather_*.json      # Dữ liệu thô từ API
│   ├── transformed_*.csv       # Dữ liệu đã xử lý
│   └── weather_data.db         # Cơ sở dữ liệu SQLite
│
├── output/                      # Kết quả phân tích
│   ├── *.png                   # Các biểu đồ
│   ├── ANALYSIS_REPORT.txt     # Báo cáo phân tích
│   └── weather_data_*.csv      # Dữ liệu xuất ra
│
└── logs/                        # Nhật ký hoạt động
    └── *.log
```

---

## 🔧 Chi Tiết Quy Trình Xử Lý

### **Bước 1: THU THẬP DỮ LIỆU** (extract_data.py)
**Công cụ sử dụng:** `requests`, `json`, `logging`

**Cách hoạt động:**
- Gọi API OpenWeatherMap cho từng thành phố
- Lấy thông tin: nhiệt độ, độ ẩm, áp suất, gió, mây, thời tiết
- Cơ chế thử lại (3 lần nếu gặp lỗi)
- Lưu dữ liệu thô vào file JSON

**Dữ liệu đầu ra:** `raw_weather_YYYYMMDD_HHMMSS.json`

---

### **Bước 2: XỬ LÝ DỮ LIỆU** (transform_data.py)
**Công cụ sử dụng:** `pandas`, `numpy`

**Cách hoạt động:**
- Đọc file JSON dữ liệu thô
- **Kiểm tra chất lượng dữ liệu:**
  - Kiểm tra nhiệt độ hợp lý (từ -50°C đến 60°C)
  - Kiểm tra độ ẩm (từ 0% đến 100%)
  - Loại bỏ dữ liệu trùng lặp
- **Tính toán các trường mới:**
  - Chỉ số nóng bức (Heat Index)
  - Chỉ số lạnh do gió (Wind Chill)
  - Mức độ thoải mái (Thoải mái/Nóng/Ẩm/Lạnh)
- **Trích xuất đặc trưng thời gian:**
  - Giờ, ngày trong tuần, ngày tháng
- Lưu dữ liệu đã xử lý vào CSV

**Dữ liệu đầu ra:** `transformed_weather_YYYYMMDD_HHMMSS.csv`

---

### **Bước 3: LƯU TRỮ** (load_data.py)
**Công cụ sử dụng:** `sqlite3`, `pandas`, `sqlalchemy`

**Cách hoạt động:**
- Kết nối với cơ sở dữ liệu SQLite
- Tạo bảng (nếu chưa có)
- Chèn dữ liệu với xử lý trùng lặp (bỏ qua nếu đã tồn tại)
- Tạo thống kê tổng hợp
- Theo dõi chất lượng dữ liệu

**Dữ liệu đầu ra:** `weather_data.db` (cơ sở dữ liệu SQLite)

---

### **Bước 4: PHÂN TÍCH** (simple_analysis.py)
**Công cụ sử dụng:** `pandas`, `matplotlib`, `seaborn`, `sqlite3`

**Cách hoạt động:**
- Truy vấn dữ liệu từ cơ sở dữ liệu
- Tính toán thống kê (trung bình, nhỏ nhất, lớn nhất, độ lệch chuẩn)
- Nhóm theo thành phố
- **Tạo 4 biểu đồ:**
  1. Phân bố nhiệt độ theo thành phố (boxplot)
  2. Mối quan hệ nhiệt độ - độ ẩm (scatter plot)
  3. Phân bố thời tiết (pie chart)
  4. Nhiệt độ trung bình theo thành phố (bar chart)
- Tạo báo cáo văn bản
- Xuất dữ liệu ra CSV

**Dữ liệu đầu ra:**
- `01_temperature_by_city.png` - Biểu đồ nhiệt độ theo thành phố
- `02_temp_vs_humidity.png` - Biểu đồ nhiệt độ - độ ẩm
- `03_weather_distribution.png` - Biểu đồ phân bố thời tiết
- `04_avg_temp_bar.png` - Biểu đồ nhiệt độ trung bình
- `ANALYSIS_REPORT.txt` - Báo cáo phân tích
- `weather_data_*.csv` - Dữ liệu xuất ra

---

## 📊 Kết Quả Thực Tế

### Thống Kê (24 bản ghi dữ liệu)

| Thành phố | Nhiệt độ TB | Thấp nhất | Cao nhất |
|-----------|-------------|-----------|----------|
| Hồ Chí Minh | 28.54°C | 25.60°C | 30.01°C |
| Cần Thơ | 27.99°C | 23.99°C | 29.99°C |
| Đà Nẵng | 24.66°C | 21.99°C | 25.99°C |
| Hà Nội | 23.17°C | 21.00°C | 24.00°C |

### Phát Hiện Chính
- 🔥 **Nóng nhất:** Hồ Chí Minh (28.54°C)
- ❄️ **Mát nhất:** Hà Nội (23.17°C)
- 💧 **Ẩm nhất:** Hà Nội (73%)
- ☁️ **Thời tiết:** 92% có mây, 8% quang đãng

---

## 🛠️ Công Nghệ Sử Dụng

| Phân loại | Công cụ |
|----------|---------|
| **Ngôn ngữ lập trình** | Python 3.11 |
| **Xử lý dữ liệu** | Pandas, NumPy |
| **Cơ sở dữ liệu** | SQLite, SQLAlchemy |
| **Trực quan hóa** | Matplotlib, Seaborn |
| **Gọi API** | Requests |
| **Môi trường** | Virtual Environment (venv) |
| **Nguồn dữ liệu** | OpenWeatherMap API |

---

## ✨ Tính Năng Nổi Bật

### Xử Lý Dữ Liệu
- ✅ **Xử lý lỗi:** Try-except, cơ chế thử lại (3 lần)
- ✅ **Kiểm tra dữ liệu:** Kiểm tra phạm vi, phát hiện ngoại lệ
- ✅ **Ngăn trùng lặp:** Ràng buộc duy nhất, bỏ qua nếu đã tồn tại
- ✅ **Ghi nhật ký:** Lưu vào file và hiển thị console
- ✅ **Nạp dữ liệu tăng dần:** Thêm dữ liệu mới, bỏ qua dữ liệu cũ

### Chất Lượng Dữ Liệu
- ✅ Kiểm tra nhiệt độ hợp lý (-50°C đến 60°C)
- ✅ Kiểm tra độ ẩm hợp lý (0% đến 100%)
- ✅ Phát hiện giá trị thiếu
- ✅ Phát hiện bản ghi trùng lặp
- ✅ Kiểm tra tính nhất quán dữ liệu

### Phân Tích
- ✅ Thống kê mô tả
- ✅ Tổng hợp theo nhóm
- ✅ Phân tích tương quan
- ✅ Biểu đồ chuyên nghiệp
- ✅ Báo cáo tự động

---

## 🎓 Kỹ Năng Thể Hiện

### Kỹ Năng Kỹ Thuật
- **Tích hợp API:** REST API, xác thực, giới hạn tốc độ
- **Pipeline ETL:** Thiết kế mô hình Extract, Transform, Load
- **Kiểm tra dữ liệu:** Kiểm tra chất lượng, xử lý lỗi
- **Thao tác cơ sở dữ liệu:** Thiết kế schema, CRUD, truy vấn
- **Phân tích dữ liệu:** Phân tích thống kê, thao tác pandas
- **Trực quan hóa dữ liệu:** Biểu đồ, đồ thị, kể chuyện bằng hình ảnh
- **Best Practices Python:** Code module hóa, ghi log, tài liệu

### Kỹ Năng Mềm
- Lập kế hoạch và thực hiện dự án
- Giải quyết vấn đề
- Viết tài liệu kỹ thuật
- Quản lý thời gian

---

## 🚧 Hướng Phát Triển

### Ngắn hạn
- [ ] Thêm nhiều thành phố hơn
- [ ] Tự động hóa theo lịch (cron job/Task Scheduler)
- [ ] Trang web hiển thị dữ liệu đơn giản (Flask/Streamlit)
- [ ] Thông báo qua email

### Dài hạn
- [ ] Triển khai lên cloud (AWS/GCP/Azure)
- [ ] Điều phối với Apache Airflow (môi trường Linux)
- [ ] Dự đoán bằng Machine Learning
- [ ] Xử lý dữ liệu thời gian thực
- [ ] Trang web tương tác (Plotly Dash)
- [ ] API endpoint (FastAPI)

---

## 🐛 Xử Lý Sự Cố

### Khóa API không hoạt động
**Giải pháp:** Đợi 10-15 phút sau khi tạo khóa mới

### Lỗi import thư viện
**Giải pháp:**
```bash
# Kích hoạt môi trường ảo
venv\Scripts\activate

# Cài lại thư viện
pip install -r requirements.txt
```

### Cơ sở dữ liệu bị khóa
**Giải pháp:** Đóng tất cả kết nối đến cơ sở dữ liệu

### Lỗi Unicode trong logs
**Giải pháp:** Không ảnh hưởng tính năng, có thể bỏ qua

---

## 📈 Ứng Dụng Thực Tế

1. **Giám sát thời tiết:** Theo dõi xu hướng thời tiết giữa các thành phố
2. **Quy hoạch đô thị thông minh:** Ra quyết định phát triển dựa trên dữ liệu
3. **Nông nghiệp:** Lập kế hoạch trồng trọt dựa trên xu hướng thời tiết
4. **Du lịch:** Đề xuất điểm đến dựa trên thời tiết
5. **Nghiên cứu:** Phân tích và báo cáo dữ liệu khí hậu

---

## 🔮 Cân Nhắc Mở Rộng

**Hiện tại:** SQLite cục bộ, chạy thủ công  
**Sẵn sàng cho production:**
- Cơ sở dữ liệu PostgreSQL/MySQL
- Triển khai trên cloud (AWS EC2/Lambda)
- Apache Airflow để điều phối (Linux)
- Đóng gói bằng Container (Docker)
- Pipeline CI/CD (GitHub Actions)
- Giám sát và cảnh báo (Prometheus/Grafana)




