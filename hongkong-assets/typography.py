"""Неразрывные пробелы в видимом тексте, без изменения URL и атрибутов."""
import re
from html.parser import HTMLParser

SHORT = r'и|а|но|в|во|на|к|ко|с|со|у|о|об|обо|от|до|из|за|по|для|при|без|под|над|перед|через|между|не'
LETTERS = r'A-Za-zА-Яа-яЁё'


class Typography(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.parts = []
        self.heading = 0
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        self.parts.append(self.get_starttag_text())
        if re.fullmatch(r'h[1-6]', tag):
            self.heading += 1
        if tag in ('script', 'style', 'pre', 'code'):
            self.skip += 1

    def handle_startendtag(self, tag, attrs):
        self.parts.append(self.get_starttag_text())

    def handle_endtag(self, tag):
        self.parts.append(f'</{tag}>')
        if re.fullmatch(r'h[1-6]', tag):
            self.heading = max(0, self.heading - 1)
        if tag in ('script', 'style', 'pre', 'code'):
            self.skip = max(0, self.skip - 1)

    def handle_data(self, text):
        if not self.skip:
            text = re.sub(r' +(?=—)', '\u00a0', text)
            text = re.sub(r'(?<=\d) +(?=\d{3}(?:\D|$))', '\u00a0', text)
            if self.heading:
                text = re.sub(rf'\b({SHORT}) +', lambda m: m[1] + '\u00a0', text, flags=re.I)
            text = re.sub(rf'(?<![\w])([0-9]+(?:[.,][0-9]+)?(?:[%‰])?) +(?=[{LETTERS}])',
                          lambda m: m[1] + '\u00a0', text)
        self.parts.append(text)

    def handle_entityref(self, name):
        self.parts.append(f'&{name};')

    def handle_charref(self, name):
        self.parts.append(f'&#{name};')

    def handle_decl(self, decl):
        self.parts.append(f'<!{decl}>')

    def handle_comment(self, text):
        self.parts.append(f'<!--{text}-->')


def readable_html(html):
    parser = Typography()
    parser.feed(html)
    parser.close()
    return ''.join(parser.parts)
