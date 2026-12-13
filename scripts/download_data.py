"""Download MetroPT-3 (UCI) and MetroPT-2 (Zenodo) and verify md5."""
import hashlib, zipfile
from pathlib import Path
import requests
from tqdm import tqdm

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"

FILES = {
    # Davari et al. (2023), UCI, doi:10.24432/C5VW3R
    "metropt3": {
        "url": "https://archive.ics.uci.edu/static/public/791/metropt+3+dataset.zip",
        "dest": RAW / "metropt3.zip",
        "md5": "c6fb0621aaa9230f90b2924f6f4ef774",
    },
    # Veloso et al. (2022), Zenodo, doi:10.5281/zenodo.7766691
    "metropt2": {
        "url": "https://zenodo.org/records/7766691/files/MetroPT2.csv?download=1",
        "dest": RAW / "metropt2" / "MetroPT2.csv",
        "md5": "056e04fd1874eaef4697d6b6657502c3",
    },
}

def md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length", 0))
        with open(tmp, "wb") as f, tqdm(total=total, unit="B", unit_scale=True, desc=dest.name) as bar:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk); bar.update(len(chunk))
    tmp.replace(dest)

def main():
    for name, f in FILES.items():
        if not f["dest"].exists():
            print(f"Downloading {name} ...")
            download(f["url"], f["dest"])
        got = md5(f["dest"])
        print(f"{name}: md5 {'OK' if got == f['md5'] else 'MISMATCH (' + got + ')'}")
    out = RAW / "metropt3"
    if not (out / "MetroPT3(AirCompressor).csv").exists():
        with zipfile.ZipFile(FILES["metropt3"]["dest"]) as zf:
            zf.extractall(out)
    print("Done:", sorted(p.name for p in out.iterdir()))

if __name__ == "__main__":
    main()
