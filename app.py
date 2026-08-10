import streamlit as st
import pandas as pd
import os
import sys

sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from src.db_utils import get_db_schema
from src.ai_engine import execute_query_with_retry

st.set_page_config(page_title="Text-to-SQL Assistant", page_icon="", layout="wide")

st.title("Enterprise Text-to-SQL Insight Assistant")
st.markdown("---")

with st.sidebar:
    st.header("Kết Nối Cơ Sở Dữ Liệu")
    db_option = st.radio("Chọn nguồn dữ liệu:", ["Cơ sở dữ liệu mẫu (Chinook.db)", "Tải lên file SQLite riêng (.db)"])
    
    db_path = "data/Chinook.db"
    
    if db_option == "Tải lên file SQLite riêng (.db)":
        uploaded_file = st.file_uploader("Kéo thả file .db hoặc .sqlite vào đây", type=["db", "sqlite", "sqlite3"])
        if uploaded_file is not None:
            # Lưu file tải lên vào thư mục temp
            os.makedirs("data/uploaded", exist_ok=True)
            db_path = os.path.join("data/uploaded", uploaded_file.name)
            with open(db_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            st.success(f" Đã kết nối: `{uploaded_file.name}`")
        else:
            st.warning(" Vui lòng tải lên file cơ sở dữ liệu để tiếp tục.")
            db_path = None

if db_path and os.path.exists(db_path):
    schema = get_db_schema(db_path)
    
    with st.sidebar:
        with st.expander(" Xem Schema của Database hiện tại"):
            st.text(schema)

    if "messages" not in st.session_state:
        st.session_state.messages = []
        
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if "sql" in msg:
                st.code(msg["sql"], language="sql")
            if "df" in msg:
                st.dataframe(msg["df"], use_container_width=True)

    user_query = st.chat_input("Nhập câu hỏi phân tích bằng tiếng Việt...")

    if user_query:
        with st.chat_message("user"):
            st.markdown(user_query)
        st.session_state.messages.append({"role": "user", "content": user_query})
        
        with st.spinner("AI đang phân tích dữ liệu và sinh truy vấn tự động..."):
            result = execute_query_with_retry(user_query, schema, db_path)
            
        with st.chat_message("assistant"):
            if result["status"] == "success":
                st.markdown(f" **Tìm thấy dữ liệu phù hợp!** (Thành công sau `{result['attempts']}` lượt thử).")
                st.markdown("**Câu lệnh SQL được thực thi ngầm:**")
                st.code(result["sql"], language="sql")
                
                df = result["data"]
                st.markdown("**Bảng kết quả phân tích:**")
                st.dataframe(df, use_container_width=True)
                
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": "Dưới đây là kết quả phân tích trích xuất từ hệ thống dữ liệu:",
                    "sql": result["sql"],
                    "df": df
                })
                
                if len(df) > 0:
                    num_cols = df.select_dtypes(include=['number']).columns.tolist()
                    cat_cols = df.select_dtypes(include=['object']).columns.tolist()
                    
                    if num_cols and cat_cols:
                        st.markdown("---")
                        st.markdown("**Biểu đồ trực quan hóa tự động:**")
                        st.bar_chart(data=df, x=cat_cols[0], y=num_cols[0], use_container_width=True)
            else:
                st.error(f"Hệ thống thất bại sau {result['attempts']} lần tự sửa đổi cú pháp.")
                st.markdown("**Chi tiết lỗi cú pháp cuối cùng từ SQLite:**")
                st.code(result["error"], language="text")
                st.markdown("**Đoạn code SQL lỗi do mô hình sinh ra:**")
                st.code(result["sql"], language="sql")
                
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"Lỗi hệ thống: Không thể xử lý yêu cầu do lỗi SQL.",
                    "sql": result["sql"]
                })