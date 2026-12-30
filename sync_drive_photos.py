import json
import os
import re
from collections import defaultdict
import requests

FOLDER_ID = "1KHjsc7I2DZkufK6PcNxcAGihar1shmsE"
API_KEY = os.environ.get("GOOGLE_DRIVE_API_KEY", "").strip()
OUTPUT_FILE = "photos.json"

MONTH_TITLES = {
    "2026-05": "Little Beginnings",
    "2026-06": "Sun, Waves & Coming Home",
    "2026-07": "Quiet Days in July",
    "2026-08": "August Moments",
    "2026-09": "September Little Things",
    "2026-10": "October Warmth",
    "2026-11": "November Keepsakes",
    "2026-12": "December With You",
}

def extract_month(name: str, created_time: str) -> str:
    m = re.search(r"(2026)[-_]?(0[1-9]|1[0-2])", name)
    if m:
        return f"{m.group(1)}-{m.group(2)}"
    if created_time and len(created_time) >= 7:
        return created_time[:7]
    return "2026-misc"

def fetch_all_files():
    if not API_KEY:
        raise SystemExit("GOOGLE_DRIVE_API_KEY is missing.")
    url = "https://www.googleapis.com/drive/v3/files"
    params = {
        "q": f"'{FOLDER_ID}' in parents and trashed = false and mimeType contains 'image/'",
        "fields": "nextPageToken, files(id, name, createdTime, mimeType)",
        "pageSize": 1000,
        "orderBy": "createdTime asc",
        "key": API_KEY,
    }
    files = []
    while True:
        r = requests.get(url, params=params, timeout=30)
        r.raise_for_status()
        data = r.json()
        files.extend(data.get("files", []))
        token = data.get("nextPageToken")
        if not token:
            break
        params["pageToken"] = token
    return files

def main():
    files = fetch_all_files()
    grouped = defaultdict(list)

    for f in files:
        month = extract_month(f["name"], f.get("createdTime", ""))
        grouped[month].append({
            "id": f["id"],
            "name": f["name"],
            "thumb": f"https://drive.google.com/thumbnail?id={f['id']}&sz=w800",
            "full": f"https://drive.google.com/thumbnail?id={f['id']}&sz=w1600",
            "createdTime": f.get("createdTime", ""),
        })

    albums = []
    for month in sorted(grouped.keys()):
        albums.append({
            "id": month,
            "title": MONTH_TITLES.get(month, f"Moments from {month}"),
            "photos": grouped[month],
        })

    with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
        json.dump(albums, out, indent=2)

    print(f"Saved {len(files)} photos across {len(albums)} albums -> {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
