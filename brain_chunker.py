import os
import re
import json

SOURCE_DIRS = ["references/van-ban-phap-luat", "references"]
OUTPUT_FILE = "brain_knowledge.json"
MAX_CHUNK_SIZE = 2000  # Chars per sub-chunk

def find_law_title(content, filename):
    match = re.search(r'^#\s+(.*)', content, re.MULTILINE)
    if match:
        return match.group(1).strip()
    return filename.replace(".md", "").replace(".txt", "").replace("_", " ")

def split_into_articles(content):
    # Pattern to find "Điều X." or "**Điều X.**"
    # Added flexibility for whitespace and optional colon/dot
    pattern = r'(?m)^(?:\*\*|)?Điều\s+(\d+)\s*[:.]?\s*(?:\*\*|)?\s*(.*)'
    
    parts = re.split(pattern, content)
    
    articles = []
    # parts[0] is always the preamble (text before the first "Điều")
    preamble = parts[0].strip()
    if preamble:
        articles.append({"article_id": "0", "title": "Lời nói đầu/Căn cứ", "content": preamble})
    
    # Each match adds 3 elements: [captured_id, captured_title, text_after_match]
    for i in range(1, len(parts), 3):
        if i + 2 >= len(parts): break
        
        art_id = parts[i]
        art_title = parts[i+1].strip()
        art_content = parts[i+2].strip()
        
        full_text = f"Điều {art_id}. {art_title}\n\n{art_content}"
        articles.append({"article_id": art_id, "title": art_title, "content": full_text})
        
    return articles

def sub_split(text, law_name):
    if len(text) <= MAX_CHUNK_SIZE:
        return [text]
    
    chunks = []
    paragraphs = text.split('\n\n')
    current_chunk = ""
    
    for p in paragraphs:
        if len(current_chunk) + len(p) < MAX_CHUNK_SIZE:
            current_chunk += p + "\n\n"
        else:
            if current_chunk: chunks.append(current_chunk.strip())
            current_chunk = p + "\n\n"
            
    if current_chunk:
        chunks.append(current_chunk.strip())
        
    return chunks

def process():
    print("✂️  Starting to chunk legal documents...")
    all_chunks = []
    
    for s_dir in SOURCE_DIRS:
        if not os.path.exists(s_dir): continue
        for file in os.listdir(s_dir):
            if file.endswith(".md") or file.endswith(".txt"):
                path = os.path.join(s_dir, file)
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        raw_content = f.read()
                        
                    law_title = find_law_title(raw_content, file)
                    articles = split_into_articles(raw_content)
                    
                    for art in articles:
                        # Split overly long articles
                        sub_chunks = sub_split(art['content'], law_title)
                        for i, chunk_text in enumerate(sub_chunks):
                            all_chunks.append({
                                "source_law": law_title,
                                "source_path": path,
                                "article_id": art['article_id'],
                                "article_title": art['title'],
                                "content": f"VĂN BẢN: {law_title}\n{chunk_text}" if len(sub_chunks) == 1 else f"VĂN BẢN: {law_title} (Phần {i+1})\n{chunk_text}",
                                "metadata": f"{law_title} - Điều {art['article_id']}"
                            })
                except Exception as e:
                    print(f"   ⚠️ Error processing {file}: {e}")
                    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(all_chunks, f, ensure_ascii=False, indent=4)
    
    print(f"✨ Successfully created {len(all_chunks)} knowledge cells in {OUTPUT_FILE}")

if __name__ == "__main__":
    process()
