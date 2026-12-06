"""Embed local Comfortaa subsets in standalone authored SVG maps."""
import base64
from io import BytesIO
from pathlib import Path
import re
from html import unescape
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent

def comfortaa_width(text, size, bold=False):
    font = TTFont(ROOT / ('comfortaa-bold.ttf' if bold else 'comfortaa-regular.ttf'))
    cmap = font.getBestCmap()
    metrics = font['hmtx'].metrics
    width = sum(metrics[cmap.get(ord(char), '.notdef')][0] for char in text)
    width = width * size / font['head'].unitsPerEm
    font.close()
    return width

def comfortaa_svg(svg):
    text = unescape(re.sub(r'<[^>]+>', '', svg))
    faces = []
    for filename, weight in [('comfortaa-regular.ttf', 400), ('comfortaa-bold.ttf', 700)]:
        font = TTFont(ROOT / filename)
        options = subset.Options()
        worker = subset.Subsetter(options=options)
        worker.populate(text=text)
        worker.subset(font)
        buffer = BytesIO()
        font.save(buffer)
        font.close()
        data = base64.b64encode(buffer.getvalue()).decode('ascii')
        faces.append(f'@font-face{{font-family:Comfortaa;font-style:normal;font-weight:{weight};src:url(data:font/ttf;base64,{data}) format("truetype")}}')
    style = '<style>' + ''.join(faces) + 'text,tspan{font-family:Comfortaa,sans-serif}</style>'
    return svg.replace('Arial, sans-serif', 'Comfortaa, sans-serif').replace('</title>', '</title>' + style, 1)
