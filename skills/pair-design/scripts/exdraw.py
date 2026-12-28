import html
import json
import pathlib

SOURCE = 'https://github.com/SeokRae/pair-design'
BANNER = '==⚠  Switch to EXCALIDRAW VIEW in the MORE OPTIONS menu of this document. ⚠=='
_B62 = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'


class Builder:
    def __init__(self, prefix='el'):
        self.n = 0
        self.prefix = prefix

    def _base(self, kind, x, y, w, h, **kw):
        n, self.n = self.n, self.n + 1
        el = {
            'id': f'{self.prefix}{_B62[n // 62]}{_B62[n % 62]}{_B62[n % 61]}', 'type': kind,
            'x': x, 'y': y, 'width': w, 'height': h, 'angle': 0,
            'strokeColor': kw.pop('stroke', '#1e1e1e'),
            'backgroundColor': kw.pop('fill', 'transparent'),
            'fillStyle': 'solid',
            'strokeWidth': kw.pop('strokeWidth', 2),
            'strokeStyle': kw.pop('strokeStyle', 'solid'),
            'roughness': 0, 'opacity': 100, 'groupIds': [], 'frameId': None,
            'index': f'a{_B62[n // 62]}{_B62[n % 62]}',
            'roundness': kw.pop('roundness', None),
            'seed': 100000 + self.n * 7919,
            'version': 1, 'versionNonce': 200000 + self.n * 6113,
            'isDeleted': False, 'boundElements': None,
            'updated': 1, 'link': None, 'locked': False,
        }
        el.update(kw)
        return el

    def rect(self, x, y, w, h, **kw):
        return self._base('rectangle', x, y, w, h, **kw)

    def arrow(self, x, y, points, **kw):
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        return self._base('arrow', x, y, max(xs) - min(xs), max(ys) - min(ys),
                          points=[list(p) for p in points], lastCommittedPoint=None,
                          startBinding=None, endBinding=None, startArrowhead=None, endArrowhead='arrow', **kw)

    def text(self, x, y, s, size=20, align='left', **kw):
        lines = s.split('\n')
        return self._base('text', x, y, max(len(line) for line in lines) * size * 0.62, len(lines) * size * 1.25,
                          text=s, rawText=s, originalText=s, fontSize=size, fontFamily=6, textAlign=align,
                          verticalAlign='top', containerId=None, autoResize=True, lineHeight=1.25,
                          hasTextLink=False, **kw)

    def label(self, cx, y, s, size=20, **kw):
        el = self.text(0, y, s, size=size, align='center', **kw)
        el['x'] = cx - el['width'] / 2
        return el


def scene(elements, background='#ffffff'):
    return {
        'type': 'excalidraw', 'version': 2, 'source': SOURCE, 'elements': elements,
        'appState': {'theme': 'light', 'viewBackgroundColor': background, 'gridSize': 20},
        'files': {},
    }


def in_vault(path):
    starts = (pathlib.Path(path).resolve().parent, pathlib.Path.cwd())
    return any((folder / '.obsidian').is_dir() for start in starts for folder in (start, *start.parents)
               if folder != pathlib.Path.home())


def save_excalidraw(path, scn, tags=(), extra_frontmatter=()):
    texts = [f"{e['text']} ^{e['id']}" for e in scn['elements'] if e['type'] == 'text']
    tag_list = ['excalidraw'] + [t for t in tags if t != 'excalidraw']
    frontmatter = ['excalidraw-plugin: parsed', f"tags: [{', '.join(tag_list)}]", *extra_frontmatter]
    out = ('---\n\n' + '\n'.join(frontmatter) + '\n\n---\n' + BANNER + '\n\n\n# Excalidraw Data\n\n'
           '## Text Elements\n' + '\n\n'.join(texts) + '\n\n'
           '%%\n## Drawing\n```json\n' + json.dumps(scn, ensure_ascii=False, indent=1) + '\n```\n%%')
    pathlib.Path(path).write_text(out, encoding='utf-8')


def to_svg(scn, path, pad=60):
    els = scn['elements']
    minx = min(e['x'] for e in els) - pad
    miny = min(e['y'] for e in els) - pad
    width = max(e['x'] + e['width'] for e in els) + pad - minx
    height = max(e['y'] + e['height'] for e in els) + pad - miny
    background = scn['appState']['viewBackgroundColor']
    markers = sorted({e['strokeColor'] for e in els if e['type'] == 'arrow'})
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{minx} {miny} {width} {height}" '
        f'width="{width}" height="{height}">',
        '<defs>' + ''.join(
            f'<marker id="ah{c[1:]}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5"'
            f' orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
            for c in markers) + '</defs>',
        f'<rect x="{minx}" y="{miny}" width="{width}" height="{height}" fill="{background}"/>',
    ]
    for e in els:
        kind, x, y, color = e['type'], e['x'], e['y'], e['strokeColor']
        stroke = f'stroke="{color}" stroke-width="{e["strokeWidth"]}"'
        if e['strokeStyle'] == 'dashed':
            stroke += ' stroke-dasharray="10 6"'
        elif e['strokeStyle'] == 'dotted':
            stroke += ' stroke-dasharray="2 6" stroke-linecap="round"'
        if kind == 'rectangle':
            out.append(f'<rect x="{x}" y="{y}" width="{e["width"]}" height="{e["height"]}" '
                       f'rx="{12 if e["roundness"] else 0}" fill="{e["backgroundColor"]}" {stroke}/>')
        elif kind == 'arrow':
            points = ' '.join(f'{x + px},{y + py}' for px, py in e['points'])
            out.append(f'<polyline points="{points}" fill="none" {stroke} marker-end="url(#ah{color[1:]})"/>')
        elif kind == 'text':
            size = e['fontSize']
            centered = e['textAlign'] == 'center'
            tx = x + e['width'] / 2 if centered else x
            for i, line in enumerate(e['text'].split('\n')):
                out.append(f'<text x="{tx}" y="{y + size * (i + 1) * 1.05}" font-size="{size}" fill="{color}" '
                           f'font-family="Helvetica,Apple SD Gothic Neo,Noto Sans CJK KR,Malgun Gothic,sans-serif" '
                           f'text-anchor="{"middle" if centered else "start"}">{html.escape(line)}</text>')
    out.append('</svg>')
    pathlib.Path(path).write_text('\n'.join(out), encoding='utf-8')
