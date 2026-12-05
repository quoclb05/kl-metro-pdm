"""Tải MetroPT-3 (UCI) và MetroPT-2 (Zenodo) vào data/raw/.

Chạy: python scripts/download_data.py
Dữ liệu không đưa lên git (xem .gitignore).
"""
import hashlib, zipfile
from pathlib import Path
import requests
from tqdm import tqdm

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

METROPT3_URL = "https://archive.ics.uci.edu/static/public/791/metropt+3+dataset.zip"
METROPT2_RECORD = "7766691"  # Zenodo

def download(url: str, dest: Path) -> Path:
    if dest.exists():
        print(f"Đã có: {dest.name}")
        return dest
    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length", 0))
        with open(dest, "wb") as f, tqdm(total=total, unit="B", unit_scale=True, desc=dest.name) as bar:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk); bar.update(len(chunk))
    return dest

def md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    # MetroPT-3
    z = download(METROPT3_URL, RAW / "metropt3.zip")
    with zipfile.ZipFile(z) as zf:
        zf.extractall(RAW / "metropt3")
    print("MetroPT-3 md5:", md5(z))

    # MetroPT-2: lấy danh sách file qua Zenodo API
    meta = requests.get(f"https://zenodo.org/api/records/{METROPT2_RECORD}", timeout=60).json()
    out = RAW / "metropt2"; out.mkdir(exist_ok=True)
    for f in meta.get("files", []):
        name = f["key"]; url = f["links"]["self"]
        p = download(url, out / name)
        expected = f.get("checksum", "").replace("md5:", "")
        got = md5(p)
        print(f"{name}: md5 {'OK' if got == expected else 'KHÁC ' + got}")

if __name__ == "__main__":
    main()
