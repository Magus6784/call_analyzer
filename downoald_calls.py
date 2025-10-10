import requests
import os
from tqdm import tqdm

FOLDER_ID = "1dpKG-eaFg2glOovkI4sYgLyPo3mW9Ilg"
API_KEY = "AIzaSyCwLX744oYF-rQfqgm3u56x1wjatesT5Bc"
OUTPUT_DIR = "downloads"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def get_files_from_folder(folder_id):
    """Get all files metadata from a Google Drive folder"""
    files = []
    page_token = None
    while True:
        params = {
            "q": f"'{folder_id}' in parents and trashed=false",
            "fields": "nextPageToken, files(id, name, mimeType)",
            "key": API_KEY
        }
        if page_token:
            params["pageToken"] = page_token
        r = requests.get("https://www.googleapis.com/drive/v3/files", params=params)
        data = r.json()
        files.extend(data.get("files", []))
        page_token = data.get("nextPageToken")
        if not page_token:
            break
    return files

def download_file(file_id, file_name):
    """Download single file from Google Drive if it does not exist"""
    path = os.path.join(OUTPUT_DIR, file_name)
    if os.path.exists(path):
        print(f"⏭ Already exists: {file_name}")
        return
    url = f"https://drive.google.com/uc?export=download&id={file_id}"
    with requests.get(url, stream=True) as r:
        if r.status_code != 200:
            print(f"Error: {r.status_code}")
            return
        total = int(r.headers.get('content-length', 0))
        with open(path, "wb") as f, tqdm(total=total, unit='B', unit_scale=True, desc=file_name) as bar:
            for chunk in r.iter_content(1024*1024):
                f.write(chunk)
                bar.update(len(chunk))

def download_all():
    """Download all audio files from a Google Drive folder"""
    print("📂 Fetching file list...")
    files = get_files_from_folder(FOLDER_ID)
    audio_exts = (".mp3", ".wav", ".flac", ".ogg", ".m4a")
    audio_files = [f for f in files if f["name"].lower().endswith(audio_exts)]

    print(f"🎵 Found {len(audio_files)} audio files.")
    for f in audio_files:
        download_file(f["id"], f["name"])


if __name__ == "__main__":
    download_all()