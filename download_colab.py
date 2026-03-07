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

# Main logic
file_path = "homework/HW1/Understand the fundamentals of GenAI_code.txt"
if not os.path.exists(file_path):
    print(f"Error: {file_path} not found.")
    sys.exit(1)

with open(file_path, "r") as f:
    content = f.read().strip()
    # Handle case where file might contain more than just the URL
    # Extract URL using regex
    url_match = re.search(r'(https?://colab\.research\.google\.com/drive/[a-zA-Z0-9_-]+)', content)
    if url_match:
        url = url_match.group(1)
    else:
        print("Error: No valid Colab URL found in file.")
        sys.exit(1)

print(f"Found URL: {url}")

# Extract ID
match = re.search(r'drive/([a-zA-Z0-9_-]+)', url)
if not match:
    print("Error: Could not find ID in URL")
    sys.exit(1)

file_id = match.group(1)
print(f"File ID: {file_id}")

output_file = os.path.join(os.path.dirname(file_path), "Understand the fundamentals of GenAI.ipynb")
print(f"Downloading to {output_file}...")

try:
    download_file_from_google_drive(file_id, output_file)
    print("Download complete.")
except Exception as e:
    print(f"Error downloading: {e}")
