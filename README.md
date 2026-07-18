# Enterprise Text-to-SQL Insight Assistant

Trợ lý AI phân tích dữ liệu bằng ngôn ngữ tự nhiên (Tiếng Việt) chạy Local, sử dụng SLM tối ưu hóa phần cứng và tích hợp vòng lặp tự sửa lỗi tự động.

##  Tính năng cốt lõi
- **Dynamic Schema Context Injection:** Tự động phản chiếu cấu trúc DB để tối ưu hóa Context Window.
- **Self-Correction Loop:** Bắt ngoại lệ SQLite và ép LLM tự sửa lỗi cú pháp sau tối đa 3 lượt.
- **Auto Visualization:** Tự động phân tích cấu trúc dữ liệu trả về để render biểu đồ động thời gian thực.

##  Stack công nghệ
- Core Engine: **Ollama (`qwen2.5-coder:3b`)**
- Giao diện: **Streamlit**, **Pandas**, **Plotly**
- Ngôn ngữ: **Python 3.11+**

##  Hướng dẫn cài đặt

1. Clone dự án:
   ```bash
   git clone <https://github.com/TuanHocBaiCode/Text-to-SQL-Assistant>
   cd text-to-sql-assistant

2. Cài đặt thư viện:
   ```bash
    pip install -r requirements.txt

3. Chạy ứng dụng:
   ```bash
    streamlit run app.py
