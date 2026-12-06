"""Reproducible audit of publication links and local research extracts."""
from pathlib import Path
from urllib.parse import urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor
import json
import requests
from bs4 import BeautifulSoup
import pymupdf

ROOT = Path(__file__).parent
DOCS = ROOT / 'documents'
DOCS.mkdir(exist_ok=True)
BASE = 'https://www.tlb.gov.hk'
INDEX = BASE + '/tc/publications/transport/publications/index.html'

def links(url):
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    soup = BeautifulSoup(r.content, 'html.parser')
    heading = soup.find('h1')
    # The publication list is the first unordered list after the page heading.
    listing = heading.find_next('ul')
    return [{'title': a.get_text(' ', strip=True), 'url': urljoin(url, a['href'])}
            for a in listing.select('a[href]')]

def fetch(item):
    item = dict(item)
    url = item['url']
    # Archived videos are checked without downloading large media files.
    media = urlparse(url).path.lower().endswith('.wmv')
    try:
        r = requests.get(url, timeout=85, stream=True)
        item.update(status=r.status_code, resolved=r.url)
        if r.status_code != 200:
            r.close()
            return item
        if media:
            item['note'] = 'Archived video: availability checked; not transcribed.'
            r.close()
            return item
        data = r.content
        name = item['key']
        if data.startswith(b'%PDF'):
            path = DOCS / (name + '.pdf')
            path.write_bytes(data)
            doc = pymupdf.open(stream=data, filetype='pdf')
            text = '\n\n'.join(f'--- PDF PAGE {i+1} ---\n{p.get_text()}' for i,p in enumerate(doc))
            item['pages'] = len(doc)
        else:
            soup = BeautifulSoup(data, 'html.parser')
            for el in soup(['script','style','nav','header','footer']):
                el.decompose()
            text = soup.get_text('\n', strip=True)
        (DOCS / (name + '.txt')).write_text(text, encoding='utf-8')
        item['extract'] = 'hongkong-assets/documents/' + name + '.txt'
    except Exception as e:
        item['error'] = str(e)
    return item

if __name__ == '__main__':
    tc = links(INDEX)
    en = links(BASE + '/eng/publications/transport/publications/index.html')
    items = [dict(x, key=f'tc-{i+1:02}') for i,x in enumerate(tc)]
    items += [dict(x, key=f'en-{i+1:02}') for i,x in enumerate(en)]
    with ThreadPoolExecutor(max_workers=10) as pool:
        results = list(pool.map(fetch, items))
    (ROOT/'link-audit.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps([{k:v for k,v in x.items() if k != 'resolved'} for x in results], ensure_ascii=True, indent=2))
