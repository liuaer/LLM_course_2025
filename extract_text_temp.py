import fitz  # PyMuPDF
import sys
import os

pdf_path = os.path.join(os.getcwd(), "Course_Slides", "第02讲：上下文工程 (Context Engineering) — AI Agent 背后的关键技术.pdf")

try:
    doc = fitz.open(pdf_path)
    # Limit to 20 pages
    num_pages = min(len(doc), 20)
    
    print(f"Total Pages to extract: {num_pages}")
    
    for i in range(num_pages):
        page = doc.load_page(i)
        text = page.get_text()
        print(f"--- Page {i+1} ---")
        print(text)
        print("--- End of Page ---")
        
except Exception as e:
    print(f"Error: {e}")
