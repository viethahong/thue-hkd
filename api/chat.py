from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
import re
import urllib.request

app = Flask(__name__)
CORS(app)  # Bật CORS cho tất cả các nguồn

# --- LOAD ENV ---
def load_env():
    env = dict(os.environ)
    # Lấy thêm từ .env nếu chạy ở local (Vercel sẽ bỏ qua file này nếu không có trên server)
    # Đường dẫn tới .env vì api/index.py nằm trong thư mục api/
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                if line.strip() and not line.startswith('#'):
                    key, val = line.strip().split('=', 1)
                    env[key] = val.strip('"').strip("'")
    return env

ENV = load_env()
API_KEY = ENV.get('FPT_AI_API_KEY') or ENV.get('GEMINI_API_KEY')
BASE_URL = ENV.get('FPT_BASE_URL', 'https://mkp-api.fptcloud.com/v1')
MODEL = ENV.get('SYSTEM_AI_MODEL', 'Llama-3.3-70B-Instruct')

# --- LOAD KNOWLEDGE ---
def load_knowledge():
    # Load knowledge file from the same directory as this script
    k_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "brain_knowledge.json")
    if os.path.exists(k_path):
        with open(k_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

KNOWLEDGE_BASE = load_knowledge()

# --- ROUTES ---
@app.route('/api/chat', methods=['GET'])
@app.route('/chat', methods=['GET'])
@app.route('/', methods=['GET'])
def status():
    return "Hệ thống AI đã sẵn sàng! (Vui lòng dùng POST để gửi câu hỏi)", 200

# --- RAG ENGINE ---
def get_relevant_context(query, top_k=15):
    if not KNOWLEDGE_BASE:
        return "KHÔNG CÓ DỮ LIỆU."

    context_parts = []
    scored_chunks = []
    
    keywords = re.findall(r'\w+', query.lower())
    stop_words = {'là', 'của', 'với', 'cho', 'trong', 'được', 'và', 'cái', 'này', 'mình', 'giúp'}
    query_keywords = [w for w in keywords if w not in stop_words and len(w) > 1]

    for chunk in KNOWLEDGE_BASE:
        content = chunk.get('content', '')
        metadata = chunk.get('metadata', '').lower()
        score = 0
        content_lower = content.lower()
        
        words_count = max(len(content_lower.split()), 1)
        
        for kw in query_keywords:
            if kw in content_lower:
                tf = content_lower.count(kw) / words_count
                score += tf * 10
                
            if kw in metadata:
                score += 5
        
        if score > 0:
            scored_chunks.append((score, chunk))

    scored_chunks.sort(key=lambda x: x[0], reverse=True)
    for score, chunk in scored_chunks[:top_k]:
        metadata_str = chunk.get('metadata', '')
        content = chunk.get('content', '')
        context_parts.append(f"[Tài liệu: {metadata_str}]\n{content}")

    return "\n\n".join(context_parts)

# --- AI API CALL ---
def call_ai(query, context):
    if not API_KEY:
        return False, "Thiếu API Key (FPT_AI_API_KEY hoặc GEMINI_API_KEY)."

    prompt = f"""Bạn là một chuyên gia tư vấn thuế cho Hộ kinh doanh. Bạn trả lời bằng ngôn ngữ tự nhiên, thân thiện như một người đồng nghiệp giải thích cho anh em kinh doanh. Bạn RẤT HIỂU LUẬT và luôn trích dẫn nguồn văn bản nếu có.

    QUAN TRỌNG: 
    1. Hãy sử dụng những thông tin trong phần [TÀI LIỆU PHÁP LÝ LIÊN QUAN] dưới đây để làm căn cứ trả lời. Nếu tài liệu này KHÔNG LIÊN QUAN đến câu hỏi, hãy bỏ qua nó và trả lời bằng kiến thức chung của bạn (ưu tiên dùng kiến thức về Thuế HKD 2026 của Việt Nam).
    2. Đừng xưng hô "Chào anh/chị" ở mọi câu trả lời, hãy trả lời thẳng vào vấn đề một cách tự nhiên.
    3. Giữ câu trả lời ngắn gọn, xuống dòng rõ ràng, bôi đậm ý quan trọng để dễ đọc.

    [TÀI LIỆU PHÁP LÝ LIÊN QUAN]:
    {context}
    ---
    Câu hỏi của người dùng: {query}
    """

    data = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.3
    }
    
    url = f"{BASE_URL}/chat/completions"
    req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'))
    req.add_header('Content-Type', 'application/json')
    req.add_header('Authorization', f'Bearer {API_KEY}')

    try:
        response = urllib.request.urlopen(req)
        result = json.loads(response.read().decode('utf-8'))
        return True, result['choices'][0]['message']['content']
    except Exception as e:
        return False, str(e)

# --- ROUTES ---
@app.route('/api/chat', methods=['POST'])
@app.route('/chat', methods=['POST'])
@app.route('/', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_query = data.get('query', '')
        
        context = get_relevant_context(user_query)
        success, response_text = call_ai(user_query, context)
        
        return jsonify({
            "success": success,
            "response": response_text
        }), 200 if success else 500
    except Exception as e:
        return jsonify({
            "success": False,
            "response": f"❌ Lỗi: {str(e)}"
        }), 500

# Để chạy local (khi không dùng Vercel)
if __name__ == '__main__':
    port = int(ENV.get('PORT', 8082))
    print(f"Flask API running on http://localhost:{port}/api/chat")
    app.run(host='0.0.0.0', port=port, debug=True)
