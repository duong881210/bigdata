# dags/weather_pipeline_dag.py
"""
Airflow DAG để orchestrate Weather Data Pipeline
Chạy hàng giờ để thu thập dữ liệu thời tiết
"""

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta
import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)

# Import các functions từ scripts
from scripts.extract_data import extract_all_cities, save_raw_data
from scripts.transform_data import transform_data
from scripts.load_data import load_data_pipeline

# Default arguments cho DAG
default_args = {
    'owner': 'data_engineer',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email': ['your_email@example.com'],
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}


def extract_weather_data(**context):
    """
    Task 1: Extract dữ liệu từ API
    """
    print("=" * 60)
    print("🌦️  TASK 1: EXTRACTING WEATHER DATA")
    print("=" * 60)
    
    # Extract data
    weather_data = extract_all_cities()
    
    if not weather_data:
        raise ValueError("No weather data extracted!")
    
    # Save to JSON
    output_file = save_raw_data(weather_data)
    
    if not output_file:
        raise ValueError("Failed to save raw data!")
    
    # Push filename to XCom để task khác dùng
    context['ti'].xcom_push(key='raw_data_file', value=output_file)
    
    print(f"✅ Extracted {len(weather_data)} records")
    print(f"✅ Saved to: {output_file}")
    
    return output_file


def transform_weather_data(**context):
    """
    Task 2: Transform và validate dữ liệu
    """
    print("=" * 60)
    print("🔄 TASK 2: TRANSFORMING WEATHER DATA")
    print("=" * 60)
    
    # Get input file từ previous task
    ti = context['ti']
    input_file = ti.xcom_pull(task_ids='extract_data', key='raw_data_file')
    
    if not input_file:
        raise ValueError("No input file from extract task!")
    
    print(f"📂 Input file: {input_file}")
    
    # Transform data
    df = transform_data(input_file)
    
    if df is None or len(df) == 0:
        raise ValueError("Transformation failed!")
    
    # Output file sẽ được tạo tự động trong transform_data()
    # Tìm file CSV mới nhất
    import glob
    csv_files = glob.glob(os.path.join(project_root, "data", "transformed_weather_*.csv"))
    output_file = max(csv_files, key=os.path.getctime)
    
    # Push filename to XCom
    ti.xcom_push(key='transformed_data_file', value=output_file)
    
    print(f"✅ Transformed {len(df)} records")
    print(f"✅ Saved to: {output_file}")
    
    return output_file


def load_weather_data(**context):
    """
    Task 3: Load dữ liệu vào database
    """
    print("=" * 60)
    print("💾 TASK 3: LOADING WEATHER DATA TO DATABASE")
    print("=" * 60)
    
    # Get input file từ previous task
    ti = context['ti']
    input_file = ti.xcom_pull(task_ids='transform_data', key='transformed_data_file')
    
    if not input_file:
        raise ValueError("No input file from transform task!")
    
    print(f"📂 Input file: {input_file}")
    
    # Load to database
    success = load_data_pipeline(input_file)
    
    if not success:
        raise ValueError("Loading to database failed!")
    
    print("✅ Data loaded successfully to database")
    
    return "Success"


def send_success_notification(**context):
    """
    Task 4: Gửi notification khi hoàn thành
    """
    print("=" * 60)
    print("📧 TASK 4: SENDING NOTIFICATION")
    print("=" * 60)
    
    ti = context['ti']
    execution_date = context['execution_date']
    
    # Lấy thông tin từ các tasks trước
    raw_file = ti.xcom_pull(task_ids='extract_data', key='raw_data_file')
    transformed_file = ti.xcom_pull(task_ids='transform_data', key='transformed_data_file')
    
    message = f"""
    ✅ Weather Data Pipeline Completed Successfully!
    
    Execution Time: {execution_date}
    
    Files Created:
    - Raw Data: {raw_file}
    - Transformed Data: {transformed_file}
    
    Next run scheduled in 1 hour.
    """
    
    print(message)
    
    # TODO: Ở đây bạn có thể thêm code để:
    # - Gửi email
    # - Gửi Slack notification
    # - Log vào monitoring system
    
    return "Notification sent"


# Tạo DAG
dag = DAG(
    'weather_data_pipeline',
    default_args=default_args,
    description='Hourly weather data collection and processing pipeline',
    schedule_interval='@hourly',  # Chạy mỗi giờ
    catchup=False,  # Không chạy các runs đã bỏ lỡ
    tags=['weather', 'data-pipeline', 'etl'],
)

# Task 1: Extract
extract_task = PythonOperator(
    task_id='extract_data',
    python_callable=extract_weather_data,
    provide_context=True,
    dag=dag,
)

# Task 2: Transform
transform_task = PythonOperator(
    task_id='transform_data',
    python_callable=transform_weather_data,
    provide_context=True,
    dag=dag,
)

# Task 3: Load
load_task = PythonOperator(
    task_id='load_data',
    python_callable=load_weather_data,
    provide_context=True,
    dag=dag,
)

# Task 4: Notification
notification_task = PythonOperator(
    task_id='send_notification',
    python_callable=send_success_notification,
    provide_context=True,
    dag=dag,
)

# Task 5: Cleanup (optional)
cleanup_task = BashOperator(
    task_id='cleanup_old_files',
    bash_command=f'''
    # Xóa các file JSON/CSV cũ hơn 7 ngày
    find {project_root}/data -name "raw_weather_*.json" -mtime +7 -delete
    find {project_root}/data -name "transformed_weather_*.csv" -mtime +7 -delete
    echo "✅ Cleanup completed"
    ''',
    dag=dag,
)

# Thiết lập dependencies (thứ tự chạy)
extract_task >> transform_task >> load_task >> notification_task >> cleanup_task

# DAG structure:
# extract_data → transform_data → load_data → send_notification → cleanup_old_files

"""
Cách sử dụng DAG này:

1. Copy file này vào folder dags/ của Airflow

2. Test DAG:
   airflow dags test weather_data_pipeline 2024-01-01

3. Trigger manual:
   airflow dags trigger weather_data_pipeline

4. Xem trong UI:
   http://localhost:8080

5. Monitor logs:
   airflow tasks logs weather_data_pipeline extract_data <execution_date>
"""
