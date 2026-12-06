"""Simplified regional comparison from Moddlyg's CC BY-SA 3.0 district map."""
from pathlib import Path
import xml.etree.ElementTree as ET
from html import escape
from svg_font import comfortaa_svg

ROOT = Path(__file__).resolve().parent
NS = '{http://www.w3.org/2000/svg}'
source = ET.parse(ROOT / 'network-regions.svg').getroot()
colors = {'#808080': '#d5d9d6'}
for color in ['#ff6e61', '#ffb29b', '#a52602', '#e70202']:
    colors[color] = '#ed9b58'  # Hong Kong Island
for color in ['#c5bd86', '#a78268', '#bbb1bc', '#c99c7b', '#dcb97f']:
    colors[color] = '#6aaabb'  # Modern Kowloon
geometry = []
for child in source:
    if child.get('id') == 'g2894':
        break  # omit original numbering, legend, emblem and overlays
    if child.tag not in [NS + 'g', NS + 'path']:
        continue
    for node in child.iter():
        fill = node.get('fill')
        if fill:
            node.set('fill', colors.get(fill.lower(), '#b7d39b'))
    geometry.append(ET.tostring(child, encoding='unicode'))

parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1400" viewBox="0 0 1600 1400">',
         '<title>Остров Гонконг, Коулун и Новые Территории</title>',
         '<desc>Современные географические группы, не историческая граница аренды 1898 года. Новые Территории включают Лантау и другие острова.</desc>',
         '<rect width="1600" height="1400" fill="#f6faf9"/>',
         '<g font-family="Comfortaa, sans-serif" fill="#173e42">',
         '<text x="55" y="60" font-size="36" font-weight="bold">Гонконг — больше, чем остров и Коулун</text>',
         '<text x="55" y="100" font-size="22">Современные географические группы · авторская адаптация карты районов 2014 года</text>',
         '<rect x="55" y="125" width="1490" height="1040" rx="12" fill="#e3f0f5"/>',
         '<g transform="translate(90 140) scale(.93)">', *geometry, '</g>']

def label(x, y, text, width):
    parts.append(f'<rect x="{x-12}" y="{y-30}" width="{width}" height="43" rx="7" fill="white" fill-opacity=".95"/><text x="{x}" y="{y}" font-size="27" font-weight="bold">{escape(text)}</text>')

label(720, 410, 'Новые Территории', 320)
label(230, 900, 'Лантау', 140)
label(1120, 690, 'Коулун', 135)
parts.append('<path d="M1110 686L922 697" stroke="#315d66" stroke-width="2" fill="none"/>')
label(1110, 960, 'Остров Гонконг', 280)
parts.append('<path d="M1095 950L936 876" stroke="#315d66" stroke-width="2" fill="none"/>')
parts.append('<text x="1180" y="1100" font-size="20">Север ↑</text>')
for x, color, text in [(55, '#ed9b58', 'Остров Гонконг'), (470, '#6aaabb', 'Коулун'), (790, '#b7d39b', 'Новые Территории, включая острова')]:
    parts.append(f'<rect x="{x}" y="1190" width="24" height="24" rx="4" fill="{color}"/><text x="{x+35}" y="1210" font-size="23">{text}</text>')
parts += ['<text x="55" y="1260" font-size="24" font-weight="bold">1898: Новые Территории переданы Британии в аренду на 99 лет.</text>',
          '<text x="55" y="1300" font-size="22">Современный Коулун включает New Kowloon, также вошедший в расширение 1898 года.</text>',
          '<text x="55" y="1340" font-size="19">Основа: Moddlyg / Wikimedia Commons · CC BY-SA 3.0 · перекраска, новые подписи, упрощение.</text>',
          '<text x="55" y="1372" font-size="19">Не транспортная и не историческая карта. Берега и границы — по исходной карте, не съёмка 2026 года.</text>', '</g></svg>']
(ROOT / 'network-regions-comparison.svg').write_text(comfortaa_svg('\n'.join(parts)), encoding='utf-8')
print('Created regional comparison map.')
