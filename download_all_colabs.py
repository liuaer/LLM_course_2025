import requests
import re
import os
import sys

def download_file_from_google_drive(id, destination):
    URL = "https://docs.google.com/uc?export=download"

    session = requests.Session()

    response = session.get(URL, params = { 'id' : id }, stream = True)
    token = get_confirm_token(response)

    if token:
        params = { 'id' : id, 'confirm' : token }
        response = session.get(URL, params = params, stream = True)

    save_response_content(response, destination)    

def get_confirm_token(response):
    for key, value in response.cookies.items():
        if key.startswith('download_warning'):
            return value

    return None

def save_response_content(response, destination):
    CHUNK_SIZE = 32768

    with open(destination, "wb") as f:
        for chunk in response.iter_content(CHUNK_SIZE):
            if chunk: # filter out keep-alive new chunks
                f.write(chunk)

def process_txt_file(file_path):
    print(f"Processing {file_path}...")
    
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
    except Exception as e:
        print(f"  Error reading file: {e}")
        return

    # Extract URL using regex
    url_match = re.search(r'(https?://colab\.research\.google\.com/drive/[a-zA-Z0-9_-]+)', content)
    
    if not url_match:
        # Try finding generic drive link
        url_match = re.search(r'(https?://drive\.google\.com/file/d/[a-zA-Z0-9_-]+)', content)
        
    if not url_match:
        # Try finding open drive link
        url_match = re.search(r'(https?://drive\.google\.com/open\?id=[a-zA-Z0-9_-]+)', content)

    if not url_match:
        print(f"  Skipping: No valid Google Drive/Colab URL found in {os.path.basename(file_path)}")
        return

    url = url_match.group(1)
    # print(f"  Found URL: {url}")

    # Extract ID
    # Patterns:
    # .../drive/ID...
    # .../d/ID...
    # ...id=ID...
    
    file_id = None
    match = re.search(r'drive/([a-zA-Z0-9_-]+)', url)
    if match:
        file_id = match.group(1)
    else:
        match = re.search(r'/d/([a-zA-Z0-9_-]+)', url)
        if match:
            file_id = match.group(1)
        else:
            match = re.search(r'id=([a-zA-Z0-9_-]+)', url)
            if match:
                file_id = match.group(1)
    
    if not file_id:
        print(f"  Error: Could not extract File ID from URL: {url}")
        return

    # Determine output filename
    # Assuming filename is like "Name_code.txt", we want "Name.ipynb"
    dir_name = os.path.dirname(file_path)
    base_name = os.path.basename(file_path)
    
    if base_name.endswith("_code.txt"):
        new_base_name = base_name[:-9] + ".ipynb"
    elif base_name.endswith(".txt"):
        new_base_name = base_name[:-4] + ".ipynb"
    else:
        new_base_name = base_name + ".ipynb"
        
    output_file = os.path.join(dir_name, new_base_name)
    
    if os.path.exists(output_file):
        print(f"  Skipping: {new_base_name} already exists.")
        return

    print(f"  Downloading to {new_base_name}...")

    try:
        download_file_from_google_drive(file_id, output_file)
        print("  Download complete.")
    except Exception as e:
        print(f"  Error downloading: {e}")

# Main logic to walk through directories
base_dir = "homework"
if not os.path.exists(base_dir):
    print(f"Error: {base_dir} not found.")
    sys.exit(1)

txt_files = []
for root, dirs, files in os.walk(base_dir):
    for file in files:
        if file.endswith(".txt"):
            txt_files.append(os.path.join(root, file))

print(f"Found {len(txt_files)} text files.")

for txt_file in txt_files:
    process_txt_file(txt_file)
