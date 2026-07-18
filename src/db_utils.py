import sqlite3

def get_db_schema(db_path):
    """
    Tự động quét cơ sở dữ liệu SQLite và trích xuất cấu trúc Schema dạng văn bản
    để tiêm vào Prompt của LLM.
    """
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Lấy danh sách toàn bộ các bảng trong DB
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        schema_str = ""
        for table in tables:
            t_name = table[0]
            if t_name.startswith("sqlite_"): # Bỏ qua các bảng hệ thống
                continue
                
            schema_str += f"Table: {t_name}\nColumns:\n"
            
            # Lấy thông tin cột (tên, kiểu dữ liệu, khóa chính)
            cursor.execute(f"PRAGMA table_info({t_name});")
            columns = cursor.fetchall()
            for col in columns:
                is_pk = " (PK)" if col[5] == 1 else ""
                schema_str += f"  - {col[1]} ({col[2]}){is_pk}\n"
            
            # Lấy thông tin Khóa ngoại (Foreign Keys) để LLM biết đường JOIN bảng
            cursor.execute(f"PRAGMA foreign_key_list({t_name});")
            fks = cursor.fetchall()
            if fks:
                schema_str += "Foreign Keys:\n"
                for fk in fks:
                    schema_str += f"  - {t_name}.{fk[3]} -> {fk[2]}.{fk[4]}\n"
            schema_str += "\n"
            
        conn.close()
        return schema_str
    except Exception as e:
        return f"Lỗi khi đọc schema: {str(e)}"