import os
import time
import requests

save_dir = "data/raw"
os.makedirs(save_dir, exist_ok=True)

api_url = "https://api.backendless.com/C177D0DC-B3D5-818C-FF1E-1CC11BC69600/C5F2917E-C2F6-4F7D-9063-69555274134E/services/fileService/get-latest-file-listing"

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
}

print("📡 Fetching latest file listing from conflictforecast.org...")
try:
    response = requests.get(api_url, headers=headers, timeout=30)
    response.raise_for_status()
    file_list = response.json()
except Exception as e:
    print(f"❌ Error: {e}")
    exit()

print(f"\nTotal files available on server: {len(file_list)}")
print("-" * 50)

def download_file(url, dest_path, retries=3):
    for attempt in range(1, retries + 1):
        try:
            with requests.get(url, headers=headers, stream=True, timeout=60) as r:
                r.raise_for_status()
                total_size = int(r.headers.get('content-length', 0))
                downloaded = 0
                
                with open(dest_path, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=1024 * 1024): # 1MB chunks
                        if chunk:
                            f.write(chunk)
                            downloaded += len(chunk)
                            if total_size > 0:
                                percent = (downloaded / total_size) * 100
                                print(f"\r   Progress: {downloaded / (1024*1024):.2f}MB / {total_size / (1024*1024):.2f}MB ({percent:.1f}%)", end="")
                            else:
                                print(f"\r   Downloaded: {downloaded / (1024*1024):.2f}MB", end="")
                print()
            return True
        except Exception as e:
            print(f"\n   ⚠️ Attempt {attempt} failed ({e}). Retrying...")
            if os.path.exists(dest_path):
                os.remove(dest_path)
            time.sleep(2)
    return False

# Download loop for all National csv files
for item in file_list:
    name = item.get("name", "")
    public_url = item.get("publicUrl")
    name_lower = name.lower()
    
    # Grid/Subnational files bohat barri hoti hain (GBs me), unko skip karenge
    # Sirf National CSV files download hongi
    if name_lower.endswith(".csv") and "grid" not in name_lower and "subnational" not in name_lower:
        dest = os.path.join(save_dir, name)
        
        # Check if already fully downloaded
        if os.path.exists(dest) and os.path.getsize(dest) > 1024*100: # agar 100KB+ hai
            print(f"✓ Already exists: {name} ({os.path.getsize(dest)/(1024*1024):.2f} MB)")
            continue
            
        print(f"\n⬇️ Downloading: {name} ...")
        success = download_file(public_url, dest)
        if success:
            print(f"✅ Saved: {name}")

print("\n🎉 ALL NATIONAL FILES DOWNLOADED SUCCESSFULLY!")