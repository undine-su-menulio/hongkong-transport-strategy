"""Audit local page links, anchors, CSS dependencies and GitHub file limits."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import re

ROOT = Path(__file__).resolve().parent.parent

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get('id'):
            self.ids.add(attrs['id'])
        for key in ('href', 'src', 'poster'):
            if attrs.get(key):
                self.urls.append(attrs[key])

page = Links()
page.feed((ROOT / 'index.html').read_text(encoding='utf-8'))
errors = []
checked = set()

def check(url, base):
    parts = urlsplit(url)
    if parts.scheme or parts.netloc:
        return
    if not parts.path:
        if parts.fragment and unquote(parts.fragment) not in page.ids:
            errors.append('Missing anchor: ' + url)
        return
    target = base / unquote(parts.path)
    checked.add(target)
    if not target.is_file():
        errors.append('Missing file: ' + str(target.relative_to(ROOT)))

for url in page.urls:
    check(url, ROOT)
for css in (ROOT / 'hongkong-assets').glob('*.css'):
    for url in re.findall(r'url\([\s\'"]*([^\)\'"\s]+)', css.read_text(encoding='utf-8')):
        check(url, css.parent)
for path in ROOT.rglob('*'):
    if path.is_file() and '.git' not in path.parts and path.stat().st_size >= 100 * 1024 * 1024:
        errors.append('Exceeds GitHub 100 MiB limit: ' + str(path.relative_to(ROOT)))
print('Local dependencies checked:', len(checked))
print('Errors:', len(errors))
for error in errors:
    print(error)
assert not errors
