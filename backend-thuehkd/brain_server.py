import http.server
import socketserver
import json
import os
import re
import urllib.request
import urllib.error

# Load environment variables from .env
def load_env():
    env = dict(os.environ) # Start with system env (for Render/Railway)
    if os.path.exists('.env'):
        with open('.env', 'r') as f:
            for line in f:
                if line.strip() and not line.startswith('#'):
                    key, val = line.strip().split('=', 1)
                    env[key] = val.strip('"').strip("'")
    return env

ENV = load_env()
PORT = int(ENV.get('PORT', 8082))
API_KEY = ENV.get('FPT_AI_API_KEY') or ENV.get('GEMINI_API_KEY')
BASE_URL = ENV.get('FPT_BASE_URL', 'https://mkp-api.fptcloud.com/v1')
MODEL = ENV.get('SYSTEM_AI_MODEL', 'Llama-3.3-70B-Instruct')

# Load Knowledge Chunks
def load_knowledge():
    k_path = "brain_knowledge.json"
    if os.path.exists(k_path):
        with open(k_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

KNOWLEDGE_BASE = load_knowledge()

def get_relevant_context(query, top_k=15):
    """
    RAG Implementation:
    Scans the pre-processed brain_knowledge.json chunks.
    """
    if not KNOWLEDGE_BASE:
        return "KHÔNG CÓ DỮ LIỆU. Bạn cần chạy brain_chunker.py trước."

    context_parts = []
    scored_chunks = []
    
    # Simple keyword scoring
    keywords = re.findall(r'\w+', query.lower())
    stop_words = {'là', 'của', 'với', 'cho', 'trong', 'được', 'và', 'cái', 'này', 'mình', 'giúp'}
    query_keywords = [w for w in keywords if w not in stop_words and len(w) > 1]

    for chunk in KNOWLEDGE_BASE:
        content = chunk.get('content', '')
        metadata = chunk.get('metadata', '').lower()
        score = 0
        content_lower = content.lower()
        
        # Calculate TF (Term Frequency) and boost if keyword in metadata
        words_count = max(len(content_lower.split()), 1)
        
        for kw in query_keywords:
            if kw in content_lower:
                # Basic TF normalization to avoid bias towards long chunks
                tf = content_lower.count(kw) / words_count
                score += tf * 10  # Scale up score
                
            if kw in metadata:
                score += 5  # Strong boost for metadata match
        
        if score > 0:
            scored_chunks.append((score, chunk))

    # Sort and take TOP K
    scored_chunks.sort(key=lambda x: x[0], reverse=True)
    for score, chunk in scored_chunks[:top_k]:
        context_parts.append(f"--- MẢNH TRI THỨC (Score: {score}) ---\n{chunk['content']}\n")

    return "\n".join(context_parts)

def call_ai(query, context):
    system_prompt = f"""Bạn là Chuyên gia Tư vấn Thuế chính thống, chuyên sâu về các văn bản pháp luật dành cho Hộ kinh doanh (HKD) tại Việt Nam.
Nhiệm vụ của bạn: Trả lời các câu hỏi về chính sách thuế, hóa đơn, và các quy định pháp lý dựa trên kho dữ liệu tri thức được cung cấp.

QUY TẮC PHẢI TUÂN THỦ:
1. VĂN PHONG: Nghiêm túc, chính xác, khách quan và mang tính pháp lý cao. Tuyệt đối không sử dụng ngôn từ suồng sã hoặc thân thiện quá mức.
2. CẤU TRÚC PHẢN HỒI: Trả lời trực tiếp vào nội dung câu hỏi. Không ghi nhãn "Phần 1", "Phần 2", "Phần 3"... mà trình bày câu trả lời một cách mạch lạc và chuyên nghiệp.
3. DẪN CHIẾU LUẬT: Mọi khẳng định phải đi kèm dẫn chiếu chính xác đến Điều, Khoản, và tên văn bản Luật/Nghị định (Ví dụ: "Theo Điều 5 Thông tư...").
4. TRÍCH DẪN NGUỒN: Cuối câu trả lời, liệt kê danh sách các văn bản pháp luật gốc (tên file) đã được sử dụng để tra cứu.
5. GIỚI HẠN DỮ LIỆU: Chỉ trả lời dựa trên thông tin có trong 'KHO TRI THỨC THUẾ' bên dưới. Nếu không tìm thấy thông tin phù hợp, hãy thông báo rằng dữ liệu hiện tại chưa bao gồm nội dung này.

--- KHO TRI THỨC THUẾ (DỮ LIỆU PHÁP LUẬT CHÍNH THỐNG) ---
{context}
"""
    
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query}
        ],
        "temperature": 0.3
    }

    url = f"{BASE_URL.rstrip('/')}/chat/completions"
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {API_KEY}',
        'api-key': API_KEY,
        'x-api-key': API_KEY,
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers)

    try:
        response = urllib.request.urlopen(req)
        result = json.loads(response.read().decode('utf-8'))
        return True, result['choices'][0]['message']['content']
    except Exception as e:
        return False, str(e)

class BrainHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_POST(self):
        try:
            if self.path == '/api/chat':
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                data = json.loads(post_data.decode('utf-8'))
                
                user_query = data.get('query', '')
                
                # Step 1: Get Context
                context = get_relevant_context(user_query)
                
                # Step 2: Call AI
                success, response_text = call_ai(user_query, context)
                
                # Step 3: Respond
                self.send_response(200 if success else 500)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                
                result = {
                    "success": success,
                    "response": response_text
                }
                self.wfile.write(json.dumps(result).encode('utf-8'))
            else:
                self.send_response(404)
                self.end_headers()
        except Exception as e:
            print(f"❌ SERVER ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
            self.send_response(500)
            self.end_headers()
            self.wfile.write(json.dumps({"success": False, "response": str(e)}).encode('utf-8'))

def run_server():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", PORT), BrainHandler) as httpd:
        print(f"🚀 Thuế HKD Brain Server is running at: http://localhost:{PORT}")
        print(f"AI Model: {MODEL}")
        print("Ready to assist!")
        httpd.serve_forever()

if __name__ == "__main__":
    run_server()
