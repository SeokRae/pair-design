import datetime
import pathlib
import sys
import unicodedata

from exdraw import Builder, in_vault, save_excalidraw, scene, to_svg

INK, GRAY, RED, GREEN, BLUE, ORANGE = '#1e1e1e', '#868e96', '#e03131', '#2f9e44', '#1971c2', '#e8590c'
BAD, GOOD, INFO = ('#ffe3e3', RED), ('#d3f9d8', GREEN), ('#d0ebff', BLUE)
WARN, PLAIN, MUTED = ('#ffe8cc', ORANGE), ('#ffffff', INK), ('#f1f3f5', GRAY)
WIDTH, PANEL_W, PANEL_H = 1240, 605, 212

__all__ = ['Board', 'BAD', 'GOOD', 'INFO', 'WARN', 'PLAIN', 'MUTED', 'INK', 'GRAY', 'RED', 'GREEN', 'BLUE', 'ORANGE']


def text_width(text, size):
    def char(c):
        return .93 if unicodedata.east_asian_width(c) in 'WF' else .30 if c == ' ' else .56
    return max(sum(char(c) for c in line) for line in text.split('\n')) * size


class Board:
    def __init__(self, prefix, title, subtitle):
        self.builder, self.elements, self.problems = Builder(prefix), [], []
        self.rows, self.y = 0, 92
        self.text(0, 0, title, 28)
        self.text(0, 42, subtitle, 18, GRAY)

    def text(self, x, y, text, size=16, color=INK, center=False, max_width=None):
        if max_width and text_width(text, size) > max_width:
            self.problems.append(f'가로 {round(text_width(text, size) - max_width)} 넘침: {text!r}')
        make = self.builder.label if center else self.builder.text
        self.elements.append(make(x, y, text, size, stroke=color))

    def rect(self, x, y, w, h, style=PLAIN, stroke_width=1.5):
        self.elements.append(self.builder.rect(x, y, w, h, fill=style[0], stroke=style[1], strokeWidth=stroke_width,
                                               strokeStyle='solid', roundness={'type': 3}))

    def box(self, x, y, w, h, text, style=PLAIN, size=14):
        self.rect(x, y, w, h, style)
        height = (text.count('\n') + 1) * size * 1.25
        if height > h - 4:
            self.problems.append(f'세로 {round(height - h + 4)} 넘침: {text!r}')
        self.text(x + w / 2, y + (h - height) / 2, text, size, center=True, max_width=w - 8)

    def arrow(self, x1, y1, x2, y2, color=INK, style='solid'):
        self.elements.append(self.builder.arrow(x1, y1, [[0, 0], [x2 - x1, y2 - y1]], stroke=color, strokeWidth=2,
                                                strokeStyle=style))

    def chain(self, x, y, items, height=52, gap=26):
        for i, (width, text, style) in enumerate(items):
            self.box(x, y, width, height, text, style)
            if i < len(items) - 1:
                self.arrow(x + width + 3, y + height / 2, x + width + gap - 3, y + height / 2)
            x += width + gap

    def row(self, situation, bad_title, bad_result, draw_bad, good_title, good_result, draw_good):
        self.rows += 1
        self.text(0, self.y, f'{self.rows}. {situation}', 22)
        top = self.y + 38
        for x, fill, color, title, result, draw in ((0, '#fff5f5', RED, bad_title, bad_result, draw_bad),
                                                    (WIDTH - PANEL_W, '#f4fcf5', GREEN, good_title, good_result, draw_good)):
            self.rect(x, top, PANEL_W, PANEL_H, (fill, color))
            self.text(x + 16, top + 10, title, 16, color, max_width=PANEL_W - 30)
            self.text(x + 16, top + PANEL_H - 34, result, 18, color, max_width=PANEL_W - 30)
            draw(x + 16, top + 42)
        self.y = top + PANEL_H + 34

    def save(self, path, tags=('software-architecture',), created=None):
        drawing = scene(self.elements)
        pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
        to_svg(drawing, f'{path}.svg', 30)
        if in_vault(path):
            created = created or datetime.date.today().isoformat()
            save_excalidraw(f'{path}.excalidraw.md', drawing, tags, ['type: diagram', f'created: {created}'])
        if self.problems:
            sys.exit('\n'.join(self.problems))
