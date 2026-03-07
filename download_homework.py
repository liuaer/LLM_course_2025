import re
import os
import urllib.request
import urllib.parse
import html
import sys

# 创建保存目录
base_dir = "homework"
if not os.path.exists(base_dir):
    os.makedirs(base_dir)

base_url = "https://speech.ee.ntu.edu.tw/~hylee/GenAI-ML/"

print("Reading page.html...")
try:
    with open("page.html", "r", encoding="utf-8") as f:
        content = f.read()
except FileNotFoundError:
    print("Error: page.html not found.")
    sys.exit(1)

# 去除注释
content = re.sub(r'<!--.*?-->', '', content, flags=re.DOTALL)

# 提取 Homework 表格
# 寻找 Homework 标题后的 table
# 我们可以查找包含 "Deadline (UTC+8)" 的 table，因为 Course Materials 表格没有这个列
table_match = re.search(r'<table class="table">.*?<thead>.*?Deadline \(UTC\+8\).*?</thead>.*?<tbody>(.*?)</tbody>.*?</table>', content, re.DOTALL)

if not table_match:
    print("Error: Could not find Homework table.")
    sys.exit(1)

tbody_content = table_match.group(1)
rows = re.findall(r'<tr[^>]*>(.*?)</tr>', tbody_content, re.DOTALL)

print(f"Found {len(rows)} rows in the Homework table.")

for i, row in enumerate(rows):
    cols = re.findall(r'<td[^>]*>(.*?)</td>', row, re.DOTALL)
    if not cols:
        continue
    
    # 期望列数至少为 5 (Name, Date, Slides, Code, Video...)
    # 根据之前的输出:
    # Col 0: # (id)
    # Col 1: Name
    # Col 2: Date
    # Col 3: Slides
    # Col 4: Code
    
    if len(cols) < 5:
        continue
        
    hw_id = re.sub(r'<.*?>', '', cols[0]).strip()
    hw_name = re.sub(r'<.*?>', '', cols[1]).strip()
    
    # 清理文件名
    hw_name = html.unescape(hw_name)
    hw_name = re.sub(r'[\\/*?:"<>|]', '_', hw_name)
    hw_name = hw_name.strip()
    
    # 清理 ID 作为目录名
    hw_id = html.unescape(hw_id)
    hw_id = re.sub(r'[\\/*?:"<>|]', '_', hw_id)
    hw_id = hw_id.strip()
    
    if not hw_id:
        continue

    # 创建子目录
    target_dir = os.path.join(base_dir, hw_id)
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)
        
    # 处理 Slides
    slides_col = cols[3]
    slide_links = re.findall(r'href=["\'](.*?)["\']', slides_col)
    
    for link in slide_links:
        if link.lower().endswith('.pdf'):
            # 构建完整 URL
            if not link.startswith(('http:', 'https:')):
                clean_link = link
                if clean_link.startswith('./'):
                    clean_link = clean_link[2:]
                full_url = base_url + clean_link
            else:
                full_url = link
            
            full_url = full_url.replace(" ", "%20")
            
            # 下载 PDF
            filename = f"{hw_name}.pdf"
            save_path = os.path.join(target_dir, filename)
            
            print(f"Downloading Slide: {filename} to {target_dir}...")
            try:
                req = urllib.request.Request(
                    full_url, 
                    headers={'User-Agent': 'Mozilla/5.0'}
                )
                with urllib.request.urlopen(req) as response, open(save_path, 'wb') as out_file:
                    out_file.write(response.read())
                print(f"  Saved Slide.")
            except Exception as e:
                print(f"  Error downloading slide {full_url}: {e}")
    
    # 处理 Code
    code_col = cols[4]
    # 提取链接
    code_links = re.findall(r'href=["\'](.*?)["\']', code_col)
    
    for link in code_links:
        # 如果是链接，保存为文本文件
        # 命名为 {Name}_code.txt
        code_filename = f"{hw_name}_code.txt"
        code_path = os.path.join(target_dir, code_filename)
        
        print(f"Saving Code Link: {code_filename} to {target_dir}...")
        try:
            with open(code_path, "w", encoding="utf-8") as f:
                f.write(link)
            print(f"  Saved Code Link.")
        except Exception as e:
            print(f"  Error saving code link: {e}")

print("Homework download complete.")
