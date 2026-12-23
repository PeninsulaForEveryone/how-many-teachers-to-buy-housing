"""Download raw sources into data/raw/. Existing files are kept unless --force."""
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from pipeline.config import RAW, SOURCES


def fetch(name: str, url: str, force: bool) -> str:
    dest = RAW / name
    if dest.exists() and not force:
        return f"cached   {name}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    tmp = dest.with_name(dest.name + ".part")
    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    tmp.replace(dest)
    return f"fetched  {name}"


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    force = "--force" in sys.argv
    with ThreadPoolExecutor(4) as pool:
        for line in pool.map(lambda kv: fetch(*kv, force), SOURCES.items()):
            print(line)
