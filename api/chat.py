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
@app.route('/api/chat', methods=['GET', 'POST'])
@app.route('/chat', methods=['GET', 'POST'])
@app.route('/', methods=['GET', 'POST'])
def chat():
    if request.method == 'GET':
        return "Hệ thống AI đã sẵn sàng! (Kết nối thành công)", 200
        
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
