import os
import re
import json

WIKI_DIR = "references/van-ban-phap-luat"
OTHER_DIR = "references"
OUTPUT_INDEX = "brain_index.json"

def get_files():
    files_map = {}
    for d in [WIKI_DIR, OTHER_DIR]:
        if not os.path.exists(d): continue
        for f in os.listdir(d):
            if f.endswith(".md") or f.endswith(".txt"):
                path = os.path.join(d, f)
                files_map[path] = f
    return files_map

def extract_title(content):
    # Try to find the first H1
    match = re.search(r'^#\s+(.*)', content, re.MULTILINE)
    if match:
        return match.group(1).strip()
    return None

def weave():
    print("🕸️  Starting to weave knowledge...")
    files_map = get_files()
    index = []
    
    # Pass 1: Collect titles
    titles = {}
    for path in files_map:
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
                title = extract_title(content)
                if title:
                    titles[title] = path
                    index.append({"title": title, "path": path})
        except:
            pass
            
    # Pass 2: Insert links (Simplified version)
    # We look for titles in other files' content and wrap them in links if found
    for path in files_map:
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            original_content = content
            for title, target_path in titles.items():
                if target_path == path: continue # Don't link to self
                
                # If title is in content but not already linked
                if title in content and f"[{title}]" not in content:
                    # Very simple replacement (can be improved with regex)
                    content = content.replace(title, f"[{title}]({os.path.basename(target_path)})")
            
            if content != original_content:
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"   ✅ Links woven in: {path}")
        except:
            pass

    # Save index for RAG boosting
    with open(OUTPUT_INDEX, 'w', encoding='utf-8') as f:
        json.dump(index, f, ensure_ascii=False, indent=4)
    
    print(f"✨ Weaving complete! Index saved to {OUTPUT_INDEX}")
    
    # Trigger Chunker
    print("✂️  Triggering brain_chunker to refresh knowledge cells...")
    os.system("python3 brain_chunker.py")

if __name__ == "__main__":
    weave()
