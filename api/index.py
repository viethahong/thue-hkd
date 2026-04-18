from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
import re
import urllib.request
import ssl

app = Flask(__name__)
CORS(app)

# --- LOAD ENV ---
def load_env():
    env = dict(os.environ)
    return env

ENV = load_env()
API_KEY = ENV.get('FPT_AI_API_KEY')
BASE_URL = ENV.get('FPT_BASE_URL', 'https://mkp-api.fptcloud.com/v1')
MODEL = ENV.get('SYSTEM_AI_MODEL', 'Llama-3.3-70B-Instruct')

# --- RAG ENGINE ---
def get_relevant_context(query, top_k=15):
    try:
        k_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "brain_knowledge.json")
        if not os.path.exists(k_path):
            return "LỖI: Không tìm thấy file brain_knowledge.json tại " + k_path
            
        with open(k_path, 'r', encoding='utf-8') as f:
            kb = json.load(f)
            
        context_parts = []
        scored_chunks = []
        keywords = re.findall(r'\w+', query.lower())
        stop_words = {'là', 'của', 'với', 'cho', 'trong', 'được', 'và', 'cái', 'này', 'mình', 'giúp'}
        query_keywords = [w for w in keywords if w not in stop_words and len(w) > 1]
        
        for chunk in kb:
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
    except Exception as e:
        return f"LỖI TRUY XUẤT DỮ LIỆU: {str(e)}"

# --- AI API CALL ---
def call_ai(query, context):
    key_hint = (API_KEY[:5] + "...") if API_KEY else "Trống"
    if not API_KEY: return False, f"LỖI: Thiếu FPT_AI_API_KEY (Hiện tại: {key_hint})"
    
    prompt = (
        "Bạn là Trợ lý AI chuyên nghiệp về Thuế Hộ kinh doanh 2026.\n"
        "NHIỆM VỤ: Chỉ trả lời dựa trên thông tin trong [TÀI LIỆU] dưới đây.\n"
        "NGUYÊN TẮC:\n"
        "1. Nếu câu hỏi không liên quan đến Thuế HKD hoặc không có thông tin trong [TÀI LIỆU], hãy trả lời: "
        "'Xin lỗi, tôi là trợ lý chuyên sâu về Thuế HKD 2026. Tôi chỉ có thể trả lời các vấn đề dựa trên dữ liệu pháp luật có trong thư viện. Vui lòng đặt câu hỏi liên quan.'\n"
        "2. Tuyệt đối không sử dụng kiến thức bên ngoài hoặc tự ý sáng tạo thông tin không có trong [TÀI LIỆU].\n"
        "3. Luôn trích dẫn rõ tên văn bản (Ví dụ: Nghị định 68/2026, Luật Thuế GTGT...) nếu có trong tài liệu.\n"
        "4. Trả lời thân thiện nhưng chuyên nghiệp.\n\n"
        f"[TÀI LIỆU]:\n{context}\n---\n"
        f"Câu hỏi của người dùng: {query}"
    )
    data = {"model": MODEL, "messages": [{"role": "user", "content": prompt}], "temperature": 0.3}
    
    # Bỏ qua kiểm tra SSL để tránh lỗi môi trường Vercel
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    
    url = f"{BASE_URL}/chat/completions"
    req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'))
    req.add_header('Content-Type', 'application/json')
    req.add_header('Authorization', f'Bearer {API_KEY}')
    req.add_header('api-key', API_KEY) # Thử thêm cả header này cho chắc
    req.add_header('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
    
    try:
        response = urllib.request.urlopen(req, context=ctx)
        result = json.loads(response.read().decode('utf-8'))
        return True, result['choices'][0]['message']['content']
    except Exception as e: 
        key_hint = (API_KEY[:5] + "...") if API_KEY else "Trống"
        return False, f"LỖI KẾT NỐI FPT AI: {str(e)} (Key: {key_hint})"

# --- ROUTES ---
@app.route('/', defaults={'path': ''}, methods=['GET', 'POST', 'OPTIONS'])
@app.route('/<path:path>', methods=['GET', 'POST', 'OPTIONS'])
def chat(path):
    if request.method == 'GET':
        return "Hệ thống AI đã sẵn sàng! (Vercel Mode)", 200
        
    if request.method == 'OPTIONS':
        return "", 200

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
        import traceback
        return jsonify({
            "success": False, 
            "response": f"LỖI SERVER HỆ THỐNG: {str(e)}\n{traceback.format_exc()}"
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8082)
# Force rebuild
