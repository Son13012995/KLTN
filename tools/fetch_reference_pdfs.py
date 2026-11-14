"""Download reading copies from the recorded primary sources; never publish them."""
from pathlib import Path
import concurrent.futures
import hashlib
import json
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def fetch(item):
    key, url = item
    path = ROOT / 'references' / (key + '.pdf')
    try:
        if not path.exists():
            request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (academic reference verification)'})
            with urllib.request.urlopen(request, timeout=40) as response:
                data = response.read()
            if not data.startswith(b'%PDF-'):
                raise ValueError('Response is not a PDF')
            path.write_bytes(data)
        data = path.read_bytes()
        if not data.startswith(b'%PDF-'):
            raise ValueError('Existing file is not a PDF')
        return dict(key=key, url=url, path=str(path.relative_to(ROOT)).replace('\\', '/'),
                    status='downloaded', bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    except Exception as exc:
        return dict(key=key, url=url, status='unavailable', error=str(exc))


def main():
    sources = json.loads((ROOT / 'references/download_sources.json').read_text(encoding='utf-8'))
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(fetch, sources.items()))
    (ROOT / 'references/DOWNLOAD_REPORT.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    for row in rows:
        print(row['key'], row['status'], row.get('bytes', row.get('error')))


if __name__ == '__main__':
    main()
