from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
import re
import urllib.request

app = Flask(__name__)
CORS(app)

# --- LOAD ENV ---
def load_env():
    env = dict(os.environ)
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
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
    k_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "brain_knowledge.json")
    if os.path.exists(k_path):
        with open(k_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

KNOWLEDGE_BASE = load_knowledge()

def get_relevant_context(query, top_k=15):
    if not KNOWLEDGE_BASE: return "KHÔNG CÓ DỮ LIỆU."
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
                score += (content_lower.count(kw) / words_count) * 10
            if kw in metadata: score += 5
        if score > 0: scored_chunks.append((score, chunk))
    scored_chunks.sort(key=lambda x: x[0], reverse=True)
    for score, chunk in scored_chunks[:top_k]:
        context_parts.append(f"[Tài liệu: {chunk.get('metadata', '')}]\n{chunk.get('content', '')}")
    return "\n\n".join(context_parts)

def call_ai(query, context):
    if not API_KEY: return False, "Thiếu API Key."
    prompt = f"Bạn là chuyên gia tư vấn thuế HKD. Trả lời thân thiện, trích dẫn luật.\n\n[TÀI LIỆU]:\n{context}\n---\nCâu hỏi: {query}"
    data = {"model": MODEL, "messages": [{"role": "user", "content": prompt}], "temperature": 0.3}
    url = f"{BASE_URL}/chat/completions"
    req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'))
    req.add_header('Content-Type', 'application/json')
    req.add_header('Authorization', f'Bearer {API_KEY}')
    try:
        response = urllib.request.urlopen(req)
        result = json.loads(response.read().decode('utf-8'))
        return True, result['choices'][0]['message']['content']
    except Exception as e: return False, str(e)

# --- CATCH ALL ROUTE ---
@app.route('/', defaults={'path': ''}, methods=['GET', 'POST', 'OPTIONS'])
@app.route('/<path:path>', methods=['GET', 'POST', 'OPTIONS'])
def catch_all(path):
    if request.method == 'GET':
        return f"Hệ thống AI đã sẵn sàng! (Path: {path})", 200
        
    if request.method == 'OPTIONS':
        return "", 200

    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "response": "Không nhận được dữ liệu JSON"}), 400
            
        user_query = data.get('query', '')
        context = get_relevant_context(user_query)
        success, response_text = call_ai(user_query, context)
        return jsonify({"success": success, "response": response_text}), 200 if success else 500
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        return jsonify({
            "success": False, 
            "response": f"❌ LỖI SERVER CHI TIẾT:\n{error_detail}"
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8082)
