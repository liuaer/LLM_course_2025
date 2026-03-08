import os
import fitz  # PyMuPDF
import google.generativeai as genai
from PIL import Image
import glob
import time
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# Configure Gemini API
api_key = os.environ.get("GOOGLE_API_KEY")
if not api_key:
    logging.error("GOOGLE_API_KEY environment variable not set. Please set it before running.")
    exit(1)

genai.configure(api_key=api_key)

# Use gemini-1.5-flash for balance of speed, cost, and multimodal capabilities
# If 1.5-flash is not available, try gemini-1.5-pro or gemini-1.0-pro-vision
MODEL_NAME = 'gemini-2.5-flash' 
model = genai.GenerativeModel(MODEL_NAME)

PROMPT = """
你是一位资深的人工智能研究员。这是一张关于生成式 AI (GenAI) 和大语言模型 (LLM) 的课程幻灯片。
请用**简体中文**为具备大学学历的读者解析这张幻灯片，要求内容**深刻且简洁**。

请完成以下任务：

1.  **核心内容提取**：
    *   提取幻灯片中的关键文本、公式和图表信息。
    *   整理为结构化的 Markdown 格式。

2.  **深度解析 (Focus on GenAI/LLM)**：
    *   **重点关注**：与大模型、生成式 AI 相关的机制、算法原理、模型架构、训练策略或应用范式。
    *   **忽略基础**：对于通用的计算机科学、数学或机器学习基础概念（如简单的矩阵运算、基础神经网络定义等），无需展开解释，除非它们在当前上下文中具有特殊的变体或含义。
    *   **深刻洞察**：解释该页内容在 LLM 领域中的位置、意义或与其他技术的联系。如果涉及图表，请直接阐述其背后的技术原理或实验结论，避免表面描述。

3.  **关键点总结**：
    *   列出 1-3 个核心技术要点或结论。

**输出要求**：
*   **语言**：简体中文。
*   **风格**：专业、学术、干练。拒绝废话和过度通俗化。
*   **格式**：直接输出 Markdown，无开场白或结束语。
"""

def call_gemini_with_retry(img, max_retries=3):
    """Calls Gemini API with exponential backoff."""
    for attempt in range(max_retries):
        try:
            # Generate content
            response = model.generate_content([PROMPT, img])
            return response.text
        except Exception as e:
            wait_time = (2 ** attempt) * 2  # 2, 4, 8 seconds
            logging.warning(f"Gemini API error (attempt {attempt + 1}/{max_retries}): {e}. Retrying in {wait_time}s...")
            time.sleep(wait_time)
            
    logging.error("Max retries reached for Gemini API call.")
    return None

def process_page(page, page_num, images_dir):
    """Process a single PDF page: save image and generate explanation."""
    try:
        # Save image
        # dpi=150 is usually sufficient for OCR/Vision models and keeps file size reasonable
        pix = page.get_pixmap(dpi=150)
        img_filename = f"page_{page_num + 1}.png"
        img_path = os.path.join(images_dir, img_filename)
        pix.save(img_path)
        
        # Prepare image for Gemini
        img = Image.open(img_path)
        
        # Call Gemini API
        response_text = call_gemini_with_retry(img)
        
        if response_text is None:
            return img_filename, "*API 调用失败，请稍后重试或检查 API Key 配额。*"
            
        return img_filename, response_text
        
    except Exception as e:
        logging.error(f"Error processing page {page_num + 1}: {e}")
        return None, f"*处理第 {page_num + 1} 页时发生内部错误: {e}*"

def process_pdf(pdf_path, output_dir):
    pdf_name = os.path.splitext(os.path.basename(pdf_path))[0]
    logging.info(f"Start processing PDF: {pdf_name}")
    
    # Create output directories
    slide_output_dir = os.path.join(output_dir, pdf_name)
    images_dir = os.path.join(slide_output_dir, "images")
    os.makedirs(images_dir, exist_ok=True)
    
    md_file_path = os.path.join(slide_output_dir, f"{pdf_name}.md")
    
    # Skip if already processed (simple check)
    # You can enhance this by checking page counts or using a tracking file
    if os.path.exists(md_file_path) and os.path.getsize(md_file_path) > 100:
        logging.info(f"Markdown file {md_file_path} already exists and is not empty. Skipping...")
        return

    try:
        doc = fitz.open(pdf_path)
    except Exception as e:
        logging.error(f"Failed to open PDF {pdf_path}: {e}")
        return

    num_pages = len(doc)
    # Limit to 20 pages by default
    num_pages = min(num_pages, 20)
    logging.info(f"Total pages: {len(doc)}. Processing first {num_pages} pages.")
        
    with open(md_file_path, 'w', encoding='utf-8') as md_file:
        md_file.write(f"# {pdf_name}\n\n")
        
        for page_num in range(num_pages):
            logging.info(f"Processing page {page_num + 1}/{num_pages} of {pdf_name}")
            
            page = doc.load_page(page_num)
            img_filename, explanation = process_page(page, page_num, images_dir)
            
            # Write to Markdown
            md_file.write(f"## 第 {page_num + 1} 页\n\n")
            if img_filename:
                # Use relative path for markdown portability
                rel_img_path = os.path.join("images", img_filename)
                # Ensure forward slashes for markdown compatibility even on Windows
                rel_img_path = rel_img_path.replace("\\", "/")
                md_file.write(f"![Page {page_num + 1}]({rel_img_path})\n\n")
            
            md_file.write(explanation + "\n\n")
            md_file.write("---\n\n")
            
            # Flush to save progress immediately
            md_file.flush()
            
            # Rate limiting: 2 seconds sleep between requests to be safe
            # Adjust this based on your API tier
            time.sleep(2)
            
    logging.info(f"Finished processing {pdf_name}. Saved to {md_file_path}")

def main():
    # Define input and output directories
    input_dir = "Course_Slides"
    output_dir = "Course_Slides_Markdown"
    
    if not os.path.exists(input_dir):
        logging.error(f"Input directory '{input_dir}' not found.")
        return

    os.makedirs(output_dir, exist_ok=True)
    
    # Get specific PDF file
    target_pdf = "第02讲：上下文工程 (Context Engineering) — AI Agent 背后的关键技术.pdf"
    pdf_path = os.path.join(input_dir, target_pdf)
    
    if os.path.exists(pdf_path):
        pdf_files = [pdf_path]
    else:
        logging.warning(f"Target PDF '{target_pdf}' not found in {input_dir}. Falling back to all PDFs.")
        # Get all PDF files
        pdf_files = glob.glob(os.path.join(input_dir, "*.pdf"))
        pdf_files.sort()
    
    if not pdf_files:
        logging.warning("No PDF files found in Course_Slides/")
        return
        
    logging.info(f"Found {len(pdf_files)} PDF files to process.")
    
    # Process each PDF
    for pdf_path in pdf_files:
        process_pdf(pdf_path, output_dir)

if __name__ == "__main__":
    main()
