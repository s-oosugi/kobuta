import os
import requests
import re
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, unquote

BASE_URL = "https://www.kobutawedding.com/"
OUTPUT_DIR = "."

# Visited set to avoid cycles
visited = set()

def download_file(url, filepath):
    try:
        # Remove query parameters for the filename
        clean_filepath = filepath.split('?')[0]
        # Unquote the filepath (e.g. %28 -> ()
        clean_filepath = unquote(clean_filepath)
        
        if os.path.exists(clean_filepath):
            return True

        response = requests.get(url)
        response.raise_for_status()
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(clean_filepath), exist_ok=True)
        
        with open(clean_filepath, "wb") as f:
            f.write(response.content)
        print(f"Downloaded: {url} -> {clean_filepath}")
        return True
    except Exception as e:
        print(f"Failed to download {url}: {e}")
        return False

def process_css(css_url, css_content):
    # Find url(...) in CSS
    urls = re.findall(r'url\((.*?)\)', css_content)
    for asset_url in urls:
        asset_url = asset_url.strip(' \'"')
        if asset_url.startswith('data:'):
            continue
            
        abs_url = urljoin(css_url, asset_url)
        parsed = urlparse(abs_url)
        if parsed.netloc == urlparse(BASE_URL).netloc:
            local_path = parsed.path.lstrip("/")
            if not local_path: continue
            download_file(abs_url, os.path.join(OUTPUT_DIR, local_path))

def process_page(url, relative_path):
    # Normalize URL to avoid duplicates (ignore fragments)
    url = url.split('#')[0]
    
    if url in visited:
        return
    visited.add(url)
    
    print(f"Processing page: {url}")
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, "html.parser")
        
        # Download linked assets
        # CSS
        for link in soup.find_all("link", rel="stylesheet", href=True):
            href = link["href"]
            abs_url = urljoin(url, href)
            parsed = urlparse(abs_url)
            if parsed.netloc == urlparse(BASE_URL).netloc:
                local_path = parsed.path.lstrip("/")
                if not local_path: continue
                
                # Download CSS file
                local_css_path = os.path.join(OUTPUT_DIR, local_path)
                if download_file(abs_url, local_css_path):
                    # If downloaded (or existed), read it to find assets
                    try:
                        with open(local_css_path.split('?')[0], 'r', encoding='utf-8', errors='ignore') as f:
                            css_content = f.read()
                            process_css(abs_url, css_content)
                    except Exception as e:
                        print(f"Error processing CSS {local_css_path}: {e}")

        # JS
        for script in soup.find_all("script", src=True):
            src = script["src"]
            abs_url = urljoin(url, src)
            parsed = urlparse(abs_url)
            if parsed.netloc == urlparse(BASE_URL).netloc:
                local_path = parsed.path.lstrip("/")
                if not local_path: continue
                download_file(abs_url, os.path.join(OUTPUT_DIR, local_path))

        # Images (src, data-src, srcset)
        def process_img_src(src_val):
            if not src_val: return
            # Handle srcset (comma separated url descriptor pairs)
            candidates = src_val.split(',')
            for cand in candidates:
                # cand might be "url 1x" or just "url"
                cand_url = cand.strip().split(' ')[0]
                if not cand_url: continue
                
                abs_url = urljoin(url, cand_url)
                parsed = urlparse(abs_url)
                if parsed.netloc == urlparse(BASE_URL).netloc:
                    local_path = parsed.path.lstrip("/")
                    if not local_path: continue
                    download_file(abs_url, os.path.join(OUTPUT_DIR, local_path))

        for img in soup.find_all("img"):
            process_img_src(img.get("src"))
            process_img_src(img.get("data-src"))
            process_img_src(img.get("srcset"))
            
        for source in soup.find_all("source"):
            process_img_src(source.get("srcset"))
        
        # Save the HTML file itself
        # Remove query params from relative path if any
        relative_path = relative_path.split('?')[0]
        local_html_path = os.path.join(OUTPUT_DIR, relative_path)
        os.makedirs(os.path.dirname(local_html_path), exist_ok=True)
        with open(local_html_path, "wb") as f:
            f.write(response.content)

        # Recursively process internal links
        for a in soup.find_all("a", href=True):
            href = a["href"]
            abs_url = urljoin(url, href)
            # Remove fragment
            abs_url_no_frag = abs_url.split('#')[0]
            
            parsed = urlparse(abs_url_no_frag)
            if parsed.netloc == urlparse(BASE_URL).netloc:
                path = parsed.path.lstrip("/")
                
                # Determine target path
                if path == "" or path.endswith("/"):
                    target_path = os.path.join(path, "index.html")
                elif path.endswith(".html"):
                    target_path = path
                else:
                    continue 

                if abs_url_no_frag not in visited:
                    process_page(abs_url_no_frag, target_path)

    except Exception as e:
        print(f"Error processing {url}: {e}")

if __name__ == "__main__":
    process_page(BASE_URL, "index.html")
