"""Проверка изображений и типографики готовой презентации."""
from collections import Counter, defaultdict
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import re
from typography import SHORT, LETTERS

ROOT = Path(__file__).resolve().parent.parent


class Audit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []
        self.heading = False
        self.heading_text = ''
        self.headings = []
        self.number_gaps = []
        self.unwrapped = []
        self.photo_link = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'a':
            self.photo_link = 'photo-open' in attrs.get('class', '').split()
        if tag == 'img' and attrs.get('src'):
            self.images.append(urlsplit(attrs['src']).path)
            if not self.photo_link:
                self.unwrapped.append(attrs['src'])
        if re.fullmatch(r'h[1-6]', tag):
            self.heading = True
            self.heading_text = ''

    def handle_endtag(self, tag):
        if tag == 'a':
            self.photo_link = False
        if re.fullmatch(r'h[1-6]', tag):
            self.headings.append(self.heading_text)
            self.heading = False

    def handle_data(self, text):
        if self.heading:
            self.heading_text += text
        self.number_gaps.extend(re.findall(rf'\b\d+ +[{LETTERS}]\w*', text))


page = Audit()
page.feed((ROOT / 'index.html').read_text(encoding='utf-8'))
duplicates = {src: n for src, n in Counter(page.images).items() if n > 1}
hashes = defaultdict(list)
for src in page.images:
    hashes[sha256((ROOT / src).read_bytes()).hexdigest()].append(src)
same_bytes = [files for files in hashes.values() if len(files) > 1]
orphans = [h for h in page.headings if re.search(rf'\b({SHORT}) +', h, re.I)]
print('Images:', len(page.images))
print('Repeated paths:', duplicates)
print('Repeated image contents:', same_bytes)
print('Images without zoom link:', page.unwrapped)
print('Headings with breakable short words:', len(orphans))
print('Numbers with breakable following words:', len(page.number_gaps))
assert not (duplicates or same_bytes or page.unwrapped or orphans or page.number_gaps)
