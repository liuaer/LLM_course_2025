import re
import os
import urllib.request
import urllib.parse
import html
import sys

# 之前的下载脚本可能已经下载了一些文件，我们这里重新处理
save_dir = "slides_renamed"
if not os.path.exists(save_dir):
    os.makedirs(save_dir)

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

# 提取 Course Materials 表格
# 寻找 Course Materials 标题后的 table
# 简单起见，我们查找包含 "Slides (PDF)" 的 table
table_match = re.search(r'<table class="table">.*?<thead>.*?Slides \(PDF\).*?</thead>.*?<tbody>(.*?)</tbody>.*?</table>', content, re.DOTALL)

if not table_match:
    print("Error: Could not find Course Materials table.")
    sys.exit(1)

tbody_content = table_match.group(1)
# 分割行 - 使用更健壮的正则
rows = re.findall(r'<tr[^>]*>(.*?)</tr>', tbody_content, re.DOTALL)

tasks = []

print(f"Found {len(rows)} rows in the table.")

for row in rows:
    # 提取所有列
    cols = re.findall(r'<td[^>]*>(.*?)</td>', row, re.DOTALL)
    if not cols:
        continue
    
    # Date is col 0, Topic is col 1, Slides(PDF) is col 2, Slides(PPT) is col 3, Videos is col 4
    if len(cols) < 5:
        continue
        
    pdf_col = cols[2]
    video_col = cols[4]
    
    # 提取 PDF 链接
    # 寻找 href="..." 且内容包含 pdf
    pdf_links = re.findall(r'<a[^>]*href=["\'](.*?)["\'][^>]*>(.*?)</a>', pdf_col)
    pdfs = []
    for link, text in pdf_links:
        if link.lower().endswith('.pdf'):
             pdfs.append({'url': link, 'text': text})
             
    if not pdfs:
        continue
        
    # 提取 Video 标题
    # Video 列中可能包含多个链接，我们需要提取链接文本作为标题
    # 注意：有时候链接文本可能包含 HTML 标签
    video_links = re.findall(r'<a[^>]*href=["\'](.*?)["\'][^>]*>(.*?)</a>', video_col)
    videos = []
    for link, text in video_links:
        # 清理标题文本
        clean_text = re.sub(r'<.*?>', '', text).strip()
        # 解码 HTML 实体
        clean_text = html.unescape(clean_text)
        if clean_text:
            videos.append(clean_text)
        
    date_str = re.sub(r'<.*?>', '', cols[0]).strip()
    print(f"Row Date: {date_str}")
    # print(f"  PDFs: {[p['url'] for p in pdfs]}")
    # print(f"  Videos: {videos}")
    
    # 匹配逻辑
    if len(pdfs) == 1 and len(videos) >= 1:
        # 1对多或1对1，通常取第一个视频标题
        tasks.append({
            'url': pdfs[0]['url'],
            'filename': videos[0] + ".pdf"
        })
    elif len(pdfs) > 1:
        # 多对多或多对一
        # 针对 9/12 的特殊处理
        matched_count = 0
        for pdf in pdfs:
            pdf_url = pdf['url']
            pdf_text = pdf['text'].lower() # 链接上的文字，如 course, intro
            
            matched_video_title = None
            
            # 优先匹配策略
            if "policy" in pdf_url.lower() or "intro" in pdf_text:
                # 尝试找到包含 "規定" 或 "Policy" 的视频
                for v in videos:
                    if "規定" in v or "Policy" in v:
                        matched_video_title = v
                        break
            elif "llm" in pdf_url.lower() or "course" in pdf_text:
                # 尝试找到 "第1講" 或 "生成式AI"
                for v in videos:
                    if "第1講" in v or "生成式AI" in v:
                        matched_video_title = v
                        break
                # 如果没找到，尝试找 "簡介"
                if not matched_video_title:
                    for v in videos:
                         if "簡介" in v:
                            matched_video_title = v
                            break
            
            # 如果还是没找到，尝试按索引匹配（如果有2个PDF和2个视频）
            if not matched_video_title and len(pdfs) == len(videos):
                 # 找到当前pdf的索引
                 idx = pdfs.index(pdf)
                 matched_video_title = videos[idx]
            
            # 如果还是没找到，跳过
            if not matched_video_title:
                 print(f"  Warning: Could not match PDF {pdf_url} to a video title.")
                 continue
                 
            tasks.append({
                'url': pdf_url,
                'filename': matched_video_title + ".pdf"
            })
            matched_count += 1
        
        if matched_count == 0:
            print("  Warning: No PDFs matched for this row.")

print(f"Prepared {len(tasks)} download tasks.")

for i, task in enumerate(tasks):
    # 处理 URL
    url = task['url']
    if not url.startswith(('http:', 'https:')):
        clean_link = url
        if clean_link.startswith('./'):
            clean_link = clean_link[2:]
        url = base_url + clean_link
    
    url = url.replace(" ", "%20")
    
    # 处理文件名
    filename = task['filename']
    # 替换非法字符
    filename = re.sub(r'[\\/*?:"<>|]', '_', filename)
    filename = filename.strip()
    
    save_path = os.path.join(save_dir, filename)
    
    print(f"[{i+1}/{len(tasks)}] Downloading {filename}...")
    
    try:
        # 添加 User-Agent 头部
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        )
        with urllib.request.urlopen(req) as response, open(save_path, 'wb') as out_file:
            out_file.write(response.read())
        print(f"  Saved to {save_path}")
    except Exception as e:
        print(f"  Error downloading {url}: {e}")
