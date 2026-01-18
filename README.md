# 🌦️ Weather Data Pipeline Project

**Dự án BigData Pipeline tự động thu thập, xử lý và phân tích dữ liệu thời tiết**

---

## 📋 Mô Tả Project

Project này xây dựng một data pipeline hoàn chỉnh để:
1. ✅ Thu thập dữ liệu thời tiết từ OpenWeatherMap API
2. ✅ Xử lý và validate dữ liệu
3. ✅ Lưu trữ vào SQLite database
4. ✅ Tự động hóa với Apache Airflow
5. ✅ Phân tích và visualization

---

## 🏗️ Kiến Trúc

```
┌─────────────────┐
│  Weather API    │
└────────┬────────┘
         │ Extract
         ▼
┌─────────────────┐
│  Raw JSON Data  │
└────────┬────────┘
         │ Transform
         ▼
┌─────────────────┐
│ Cleaned CSV     │
└────────┬────────┘
         │ Load
         ▼
┌─────────────────┐
│ SQLite Database │
└────────┬────────┘
         │ Analyze
         ▼
┌─────────────────┐
│ Visualizations  │
└─────────────────┘
```

**Orchestration:** Apache Airflow (chạy mỗi giờ)

---

## 🚀 Quick Start

### 1. Clone Project
```bash
git clone <your-repo>
cd weather-data-pipeline
```

### 2. Setup Environment
```bash
# Tạo virtual environment
python -m venv venv

# Activate
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Cấu Hình API
1. Đăng ký tài khoản tại: https://openweathermap.org/api
2. Lấy API key
3. Mở file `config.py` và thay `YOUR_API_KEY_HERE` bằng API key thực

### 4. Chạy Pipeline

**Option A: Chạy Manual**
```bash
# Extract
python scripts/extract_data.py

# Transform
python scripts/transform_data.py

# Load
python scripts/load_data.py
```

**Option B: Chạy với Airflow**
```bash
# Setup Airflow
export AIRFLOW_HOME=$(pwd)
airflow db init
airflow users create --username admin --password admin --firstname Admin --lastname User --role Admin --email admin@example.com

# Start Airflow
airflow standalone

# Truy cập UI: http://localhost:8080
# Username: admin, Password: admin
```

### 5. Phân Tích Dữ Liệu
```bash
jupyter notebook notebooks/analysis.ipynb
```

---

## 📁 Cấu Trúc Project

```
weather-data-pipeline/
├── config.py                    # Configuration
├── requirements.txt             # Dependencies
├── ROADMAP_2_NGAY.md           # Detailed roadmap
├── HUONG_DAN_SETUP.md          # Setup guide
│
├── scripts/                     # ETL Scripts
│   ├── extract_data.py         # Extract từ API
│   ├── transform_data.py       # Transform & validate
│   └── load_data.py            # Load to database
│
├── dags/                        # Airflow DAGs
│   └── weather_pipeline_dag.py # Main pipeline DAG
│
├── notebooks/                   # Jupyter notebooks
│   └── analysis.ipynb          # Data analysis
│
├── data/                        # Data storage
│   ├── raw_weather_*.json      # Raw data
│   ├── transformed_*.csv       # Transformed data
│   └── weather_data.db         # SQLite database
│
├── output/                      # Outputs
│   ├── *.png                   # Charts
│   └── summary_report.txt      # Report
│
└── logs/                        # Logs
    └── *.log
```

---

## 🔧 Các Tính Năng Chính

### 1. Extract (Thu Thập)
- ✅ API integration với OpenWeatherMap
- ✅ Multi-city support (Hanoi, HCMC, Da Nang, Hai Phong, Can Tho)
- ✅ Retry mechanism
- ✅ Error handling
- ✅ Rate limiting

### 2. Transform (Xử Lý)
- ✅ Data validation
- ✅ Outlier detection
- ✅ Missing value handling
- ✅ Calculated fields:
  - Heat Index
  - Wind Chill
  - Comfort Category
- ✅ Time features extraction

### 3. Load (Lưu Trữ)
- ✅ SQLite database
- ✅ Duplicate handling
- ✅ Incremental loading
- ✅ Data quality tracking

### 4. Orchestration
- ✅ Airflow DAG
- ✅ Task dependencies
- ✅ Retry logic
- ✅ Notifications
- ✅ Auto cleanup

### 5. Analysis
- ✅ Temperature trends
- ✅ Weather distribution
- ✅ City comparisons
- ✅ Correlation analysis
- ✅ Interactive visualizations

---

## 📊 Sample Outputs

### Temperature by City
![Temperature Chart](output/temperature_by_city.png)

### Weather Distribution
![Weather Distribution](output/weather_distribution.png)

### Correlation Matrix
![Correlation](output/correlation_matrix.png)

---

## 🎯 Use Cases

1. **Weather Monitoring Dashboard**
   - Real-time weather tracking
   - Historical trends

2. **Smart City Applications**
   - Air quality monitoring
   - Urban planning

3. **Agriculture Planning**
   - Crop scheduling
   - Irrigation planning

4. **Tourism Industry**
   - Travel recommendations
   - Event planning

---

## 📈 Roadmap & Development

### Completed ✅
- [x] Basic ETL pipeline
- [x] Airflow integration
- [x] Data visualization
- [x] Database storage

### In Progress 🚧
- [ ] Real-time streaming
- [ ] Advanced ML models
- [ ] Web dashboard

### Future Plans 💡
- [ ] Forecast predictions
- [ ] Alert system
- [ ] Mobile app
- [ ] Cloud deployment (AWS/GCP)

---

## 🐛 Troubleshooting

### Issue: API key không hoạt động
**Solution:** Đợi 10-15 phút sau khi tạo key mới

### Issue: Airflow không start
**Solution:** 
```bash
# Check port
netstat -ano | findstr :8080

# Kill process if needed
taskkill /PID <PID> /F
```

### Issue: RAM không đủ
**Solution:** 
- Giảm số cities trong `config.py`
- Đóng các ứng dụng khác
- Bỏ Airflow, chạy manual scripts

### Issue: Import errors
**Solution:**
```bash
# Set PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

---

## 📚 Technologies Used

- **Python 3.10+**: Core language
- **Pandas**: Data processing
- **SQLite**: Database
- **Apache Airflow**: Orchestration
- **Matplotlib/Seaborn**: Visualization
- **Jupyter**: Analysis
- **OpenWeatherMap API**: Data source

---

## 👨‍💻 Author

**Your Name**
- GitHub: [@yourusername](https://github.com/yourusername)
- Email: your.email@example.com
- LinkedIn: [Your Profile](https://linkedin.com/in/yourprofile)

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- OpenWeatherMap for providing free API
- Apache Airflow community
- Template inspired by [databricks-airflow3.0-template](https://github.com/jayzern/databricks-airflow3.0-template)

---

## 📞 Support

Nếu gặp vấn đề:
1. Check [HUONG_DAN_SETUP.md](HUONG_DAN_SETUP.md)
2. Review [ROADMAP_2_NGAY.md](ROADMAP_2_NGAY.md)
3. Open an issue on GitHub
4. Contact me via email

---

## ⭐ Star This Repo!

Nếu project này hữu ích, đừng quên star repo! ⭐

---

**Last Updated:** January 2024
