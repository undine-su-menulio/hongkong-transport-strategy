from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin
import requests, json
from bs4 import BeautifulSoup
from PIL import Image
from io import BytesIO

ROOT = Path(__file__).parent
SOURCES = {
    'blueprint': 'https://www.info.gov.hk/gia/general/202602/06/P2026020600696.htm',
    'rail': 'https://www.info.gov.hk/gia/general/202411/26/P2024112600511.htm',
    'works': 'https://www.info.gov.hk/gia/general/202506/14/P2025061400789.htm',
    'autonomous': 'https://www.info.gov.hk/gia/general/202604/25/P2026042400645.htm',
    'boardwalk': 'https://www.info.gov.hk/gia/general/202501/23/P2025012300440.htm',
    'toll': 'https://www.info.gov.hk/gia/general/202304/26/P2023042600248.htm',
    'logistics': 'https://www.info.gov.hk/gia/general/202601/16/P2026011600420.htm',
    'bus': 'https://www.alexander-dennis.com/hong-kongs-clp-launches-electric-alexander-dennis-enviro500ev-double-deckers/',
}

def get(url):
    for attempt in range(3):
        try:
            r=requests.get(url,timeout=90)
            r.raise_for_status()
            return r
        except requests.RequestException:
            if attempt==2: raise

def run(pair):
    key,url=pair
    r=get(url)
    soup=BeautifulSoup(r.content,'html.parser')
    found=[]
    if key=='bus':
        meta=soup.select_one('meta[property="og:image"]')
        if meta: found=[(meta['content'],'Alexander Dennis Enviro500EV for CLP; publication 3 July 2025')]
    else:
        for a in soup.select('a[href]'):
            href=urljoin(url,a['href'])
            if '_photo_' in href and href.endswith('.jpg') and not href.endswith('t.jpg'):
                img=a.find('img')
                found.append((href,a.get('title') or (img.get('alt','') if img else '')))
    result=[]
    for i,(image,caption) in enumerate(found):
        file=f'{key}-{i+1:02}.jpg'
        if (ROOT/file).exists():
            im=Image.open(ROOT/file)
        else:
            raw=get(image)
            im=Image.open(BytesIO(raw.content)).convert('RGB')
            im.thumbnail((1800,1400))
            im.save(ROOT/file,quality=88)
        result.append(dict(file=file,source=url,image=image,caption=caption,width=im.width,height=im.height))
    return result

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=8) as pool:
        allphotos=[p for result in pool.map(run,SOURCES.items()) for p in result]
    (ROOT/'photo-manifest.json').write_text(json.dumps(allphotos,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(allphotos,ensure_ascii=True,indent=2))
