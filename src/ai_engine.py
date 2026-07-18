from openai import OpenAI
import sqlite3
import pandas as pd

# Khởi tạo OpenAI Client kết nối với Ollama Server chạy Local
client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")

def generate_sql(user_query, schema, error_msg=None):
    """
    Gọi Local LLM qua Ollama để dịch câu hỏi tiếng Việt sang câu lệnh SQLite.
    Tích hợp ngữ cảnh lỗi nếu đây là lượt thử lại (Self-Correction Loop).
    """
    system_prompt = (
        "Bạn là một chuyên gia cơ sở dữ liệu cấp cao chuyên về SQLite.\n"
        "Nhiệm vụ của bạn là chuyển đổi câu hỏi tiếng Việt của người dùng thành một câu lệnh SQL duy nhất.\n"
        "YÊU CẦU NGHIÊM NGẶT:\n"
        "- CHỈ trả về duy nhất chuỗi câu lệnh SQL thô.\n"
        "- KHÔNG viết câu lệnh bên trong khối mã markdown (KHÔNG dùng ```sql ... ```).\n"
        "- KHÔNG kèm bất kỳ lời giải thích hay từ ngữ nào khác ngoài SQL.\n"
        "- Chỉ dùng các bảng và cột xuất hiện trong Schema được cung cấp."
    )
    
    prompt = f"Database Schema:\n{schema}\n\nCâu hỏi của người dùng: {user_query}\n"
    
    if error_msg:
        prompt += (
            f"\n[CẢNH BÁO] Câu lệnh SQL trước đó của bạn đã bị lỗi khi thực thi!\n"
            f"Thông báo lỗi hệ thống: {error_msg}\n"
            f"Vui lòng phân tích lỗi trên, sửa lại cú pháp và trả về câu lệnh SQLite CHÍNH XÁC."
        )
        
    prompt += "\nSQL Query:"
    
    response = client.chat.completions.create(
        model="qwen2.5-coder:3b",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        temperature=0.0
    )
    return response.choices[0].message.content.strip()

def execute_query_with_retry(user_query, schema, db_path, max_retries=3):
    """
    Thực thi câu lệnh SQL vào Database. Nếu lỗi, kích hoạt vòng lặp tự sửa lỗi tự động.
    """
    error_msg = None
    sql_attempt = ""
    
    for i in range(max_retries):
        sql_attempt = generate_sql(user_query, schema, error_msg)
        
        # Hậu xử lý phòng trường hợp LLM vẫn cố tình nhét vào khối markdown
        if sql_attempt.startswith("```"):
            sql_attempt = sql_attempt.replace("```sql", "").replace("```", "").strip()
            
        try:
            conn = sqlite3.connect(db_path)
            df = pd.read_sql_query(sql_attempt, conn)
            conn.close()
            return {
                "status": "success",
                "sql": sql_attempt,
                "data": df,
                "attempts": i + 1
            }
        except Exception as e:
            error_msg = str(e)
            
    return {
        "status": "error",
        "sql": sql_attempt,
        "error": error_msg,
        "attempts": max_retries
    }