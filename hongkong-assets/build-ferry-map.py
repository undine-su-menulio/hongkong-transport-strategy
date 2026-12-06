"""Render stop-to-stop connections, not shipping lanes, from the saved TD dataset."""
from collections import defaultdict
from html import escape
from pathlib import Path
import json
import math
from svg_font import comfortaa_svg, comfortaa_width

ROOT = Path(__file__).resolve().parent
features = json.loads((ROOT / 'ferry-routes.json').read_text(encoding='utf-8-sig'))['features']
routes = defaultdict(list)
for feature in features:
    p = feature['properties']
    routes[p['routeId'], p['routeSeq']].append(feature)

def xy(point):
    lon, lat = point
    return 85 + (lon - 113.83) * 1960, 800 - (lat - 22.13) * 1450

parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="1000" viewBox="0 0 1400 1000">',
         '<title>Местные паромы Гонконга: связи между остановками по данным Transport Department</title>',
         '<rect width="1400" height="1000" fill="#f6faf9"/>',
         '<defs><clipPath id="map-area"><rect x="65" y="115" width="1275" height="715"/></clipPath></defs>',
         '<rect x="65" y="115" width="1275" height="715" fill="#dceff6"/>',
         '<g font-family="Comfortaa, sans-serif" fill="#123f43">',
         '<text x="55" y="48" font-size="30" font-weight="bold">Гонконг: местные водные сообщения</text>',
         '<text x="55" y="83" font-size="18">Авторская географическая схема по точкам остановок TD · данные загружены 06.12.2026</text>']
land = json.loads((ROOT / 'ferry-land.geojson').read_text(encoding='utf-8'))
parts.append('<g clip-path="url(#map-area)" fill="#dce7ce" stroke="#85987c" stroke-width="1">')
for feature in land['features']:
    for polygon in feature['geometry']['coordinates']:
        paths = []
        for ring in polygon:
            points = [xy(point) for point in ring]
            paths.append('M' + ' L'.join(f'{x:.1f},{y:.1f}' for x,y in points) + 'Z')
        parts.append('<path fill-rule="evenodd" d="' + ' '.join(paths) + '"/>')
parts.append('</g>')
for lon in [113.9, 114.0, 114.1, 114.2, 114.3, 114.4]:
    x, _ = xy([lon, 22.14])
    parts.append(f'<path d="M{x:.1f} 115V830" stroke="#d5e5e3"/><text x="{x:.1f}" y="855" font-size="14">{lon:.1f}° E</text>')
for lat in [22.2, 22.3, 22.4, 22.5]:
    _, y = xy([113.83, lat])
    parts.append(f'<path d="M65 {y:.1f}H1340" stroke="#d5e5e3"/><text x="8" y="{y:.1f}" font-size="13">{lat:.1f}° N</text>')
seen = set()
for group in routes.values():
    ordered = sorted(group, key=lambda f: f['properties']['stopSeq'])
    for a, b in zip(ordered, ordered[1:]):
        coords = (tuple(a['geometry']['coordinates']), tuple(b['geometry']['coordinates']))
        key = tuple(sorted(coords))
        if key in seen or coords[0] == coords[1]:
            continue
        seen.add(key)
        x1, y1 = xy(coords[0]); x2, y2 = xy(coords[1])
        parts.append(f'<path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}" stroke="#167b8c" stroke-width="2.2" stroke-opacity=".65"><title>{escape(a["properties"]["routeNameE"])}</title></path>')
points = {tuple(f['geometry']['coordinates']) for f in features}
for point in points:
    x, y = xy(point)
    parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="white" stroke="#125a64" stroke-width="1.5"/>')

labels = [
    ('Tuen Mun',113.967,22.372,-55,-20), ('Tai O',113.86,22.255,-45,25),
    ('Tung Chung',113.941,22.297,-65,-15), ('Ma Wan',114.06,22.35,-70,-10),
    ('Discovery Bay',114.017,22.30,-100,10), ('Mui Wo',114.003,22.265,-100,20),
    ('Peng Chau',114.04,22.285,-30,28), ('Cheung Chau',114.026,22.209,-110,35),
    ('Central',114.16,22.29,-85,45), ('Tsim Sha Tsui',114.17,22.298,-95,-65),
    ('Wan Chai',114.18,22.28,35,60), ('North Point',114.20,22.29,45,35),
    ('Aberdeen',114.155,22.245,40,20), ('Lamma',114.12,22.22,-80,35),
    ('Stanley',114.21,22.22,35,20), ('Po Toi',114.25,22.16,15,10),
    ('Tung Lung Island',114.29,22.25,35,20), ('Sai Kung',114.27,22.38,-85,-25),
    ('Ma Liu Shui',114.21,22.42,-120,-15), ('Tap Mun',114.36,22.47,20,25),
    ('Tung Ping Chau',114.43,22.54,-120,-20), ('Sha Tau Kok',114.22,22.55,-100,-25),
    ('Kat O / Ap Chau',114.29,22.54,0,-35), ('Lai Chi Wo',114.26,22.50,-110,20)]
for label, lon, lat, dx, dy in labels:
    target = min(points, key=lambda p: math.hypot(p[0]-lon,p[1]-lat))
    x, y = xy(target)
    parts.append(f'<path d="M{x:.1f},{y:.1f} l{dx},{dy}" stroke="#7b9394" stroke-width="1"/><rect x="{x+dx-3:.1f}" y="{y+dy-15:.1f}" width="{comfortaa_width(label, 15, bold=True)+10:.1f}" height="20" rx="3" fill="#f6faf9" fill-opacity=".9"/><text x="{x+dx:.1f}" y="{y+dy:.1f}" font-size="15" font-weight="bold" fill="#123f43">{label}</text>')
parts += ['<rect x="55" y="882" width="20" height="14" fill="#dce7ce" stroke="#85987c"/><text x="83" y="895" font-size="17">Суша</text>',
          '<rect x="165" y="882" width="20" height="14" fill="#dceff6"/><text x="193" y="895" font-size="17">Море</text>',
          '<circle cx="297" cy="889" r="4" fill="white" stroke="#125a64"/><text x="310" y="895" font-size="17">Причал</text>',
          '<path d="M430 889h35" stroke="#167b8c" stroke-width="3"/><text x="475" y="895" font-size="17">Связь соседних остановок маршрута, НЕ путь судна</text>',
          '<text x="55" y="932" font-size="18" font-weight="bold">Отрезок может пересекать сушу: он показывает связь, а не судоходный проход.</text>',
          '<text x="55" y="963" font-size="16">Данные: TD / DATA.GOV.HK. Берега: Natural Earth 1:10m, public domain; упрощены. Не для навигации.</text>',
          '</g></svg>']
(ROOT / 'network-ferries.svg').write_text(comfortaa_svg('\n'.join(parts).replace(' —', '\u00a0—')), encoding='utf-8')
print('Saved network-ferries.svg:', len(seen), 'distinct stop-to-stop segments')
