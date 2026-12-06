"""Download the supplementary transport selection; leave the old manifest intact."""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
import json
import requests
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
PHOTOS = [
    dict(file='walking-russell-street.jpg', source='https://commons.wikimedia.org/wiki/File:Russell_Street.JPG', image='https://upload.wikimedia.org/wikipedia/commons/8/84/Russell_Street.JPG', caption='Russell Street, Causeway Bay, Hong Kong.', date='2005-12-15', date_type='photograph', author='Terence Ong', license='CC BY-SA 3.0', license_url='https://creativecommons.org/licenses/by-sa/3.0/'),
    dict(file='cycling-kam-tin.jpg', source='https://www.info.gov.hk/gia/general/202009/28/P2020092800323.htm', image='https://gia.info.gov.hk/general/202009/28/P2020092800323_photo_1182018.jpg', caption='Cycle track along Pok Wai South Road near Kam Tin River.', date='2020-09-28', date_type='publication', author='HKSAR / Information Services Department'),
    dict(file='diagonal-tsim-sha-tsui.jpg', source='https://www.info.gov.hk/gia/general/202408/02/P2024080200191.htm', image='https://gia.info.gov.hk/general/202408/02/P2024080200191_photo_1278331.jpg', caption='Diagonal crossings at the junction of Carnarvon Road and Granville Road, Tsim Sha Tsui, open on August 2, 2024.', date='2024-08-02', date_type='event', author='HKSAR / Information Services Department'),
    dict(file='adaptive-signals.jpg', source='https://www.news.gov.hk/eng/2025/11/20251120/20251120_183103_322.html', image='https://www.news.gov.hk/eng/2025/11/20251120/20251120_183103_322/images/20251121173608608.jpg', caption='The Real-time Adaptive Traffic Signal System collects real-time traffic data via sensors installed at junctions and optimises green light time using AI.', date='2025-11-23', date_type='publication', author='HKSAR / Information Services Department'),
    dict(file='electric-taxi-byd.jpg', source='https://commons.wikimedia.org/wiki/File:Byd_e6_new_territories_taxi_hong_kong.jpg', image='https://upload.wikimedia.org/wikipedia/commons/8/8a/Byd_e6_new_territories_taxi_hong_kong.jpg', caption='BYD e6 electric taxi in New Territories, Hong Kong.', date='2014-07-23', date_type='photograph', author='Linuxthink', license='CC BY-SA 3.0', license_url='https://creativecommons.org/licenses/by-sa/3.0/'),
    dict(file='junction-nathan-argyle.jpg', source='https://commons.wikimedia.org/wiki/File:NathanRoadArgyleStreetJunction.jpg', image='https://upload.wikimedia.org/wikipedia/commons/9/9a/NathanRoadArgyleStreetJunction.jpg', caption='The junction between Nathan Road and Argyle Street, Hong Kong.', date='2025-01-23', date_type='photograph', author='Prince of Erebor', license='CC BY-SA 4.0', license_url='https://creativecommons.org/licenses/by-sa/4.0/'),
    dict(file='interchange-north-lantau.jpg', source='https://commons.wikimedia.org/wiki/File:Interchange_of_North_Lantau_Highway_and_Shun_Long_Road_(20181006102756).jpg', image='https://upload.wikimedia.org/wikipedia/commons/4/40/Interchange_of_North_Lantau_Highway_and_Shun_Long_Road_%2820181006102756%29.jpg', caption='Interchange of North Lantau Highway and Shun Long Road. Shun Long Road leads to the Hong Kong Port of Hong Kong–Zhuhai–Macao Bridge.', date='2018-10-06', date_type='photograph', author='N509FZ', license='CC BY-SA 4.0', license_url='https://creativecommons.org/licenses/by-sa/4.0/'),
]

def download(item):
    path = ROOT / item['file']
    if not path.exists():
        response = requests.get(item['image'], timeout=90, headers={'User-Agent': 'CityCoursePhotoResearch/1.0 (educational presentation)'})
        response.raise_for_status()
        image = Image.open(BytesIO(response.content))
        image.verify()
        path.write_bytes(response.content)
    with Image.open(path) as image:
        item.update(width=image.width, height=image.height)
    item['changes'] = 'None; original image bytes retained.'
    print(item['file'], item['width'], item['height'])
    return item

if __name__ == '__main__':
    with ThreadPoolExecutor(max_workers=1) as pool:
        manifest = list(pool.map(download, PHOTOS))
    (ROOT / 'transport-photo-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    sheet = Image.new('RGB', (1200, 320 * ((len(manifest) + 1) // 2)), '#eeeeee')
    draw = ImageDraw.Draw(sheet)
    for i, item in enumerate(manifest):
        x, y = (i % 2) * 600, (i // 2) * 320
        with Image.open(ROOT / item['file']) as image:
            thumb = ImageOps.contain(image.convert('RGB'), (580, 280))
            sheet.paste(thumb, (x, y))
        draw.text((x + 8, y + 286), item['file'], fill='black')
    sheet.save(ROOT / 'transport-contact-sheet.jpg', quality=90)
