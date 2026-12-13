"""Pop captions: 1-2 lowercase words, white Poppins ExtraBold with a black outline and a soft shadow, centred at
68 % of the height, inside a 12 % side margin, popping in (50 % -> 112 % -> 100 % in 0.17 s) on every new chunk."""
import os

import skia

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'Poppins-ExtraBold.ttf')
Y = 0.68
SIZE = 104          # px at 1080 wide
MAX_W = 0.76        # of the frame width


def width_of(text, size=SIZE):
    return skia.Font(skia.Typeface.MakeFromFile(FONT), size).measureText(text)


def chunk_at(caps, t):
    cur = None
    for c in caps:
        if t >= c['s']:
            cur = c
        else:
            break
    if cur and t < cur.get('e', 1e9):
        return cur
    return None


class Captions:
    def __init__(self, w, plan):
        self.k = w / 1080.0
        self.plan = plan
        tf = skia.Typeface.MakeFromFile(FONT)
        self.font = skia.Font(tf, SIZE)
        self.fill = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
        self.stroke = skia.Paint(AntiAlias=True, Color=skia.ColorSetRGB(18, 16, 24), Style=skia.Paint.kStroke_Style,
                                 StrokeWidth=14, StrokeJoin=skia.Paint.kRound_Join)
        self.shadow = skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(90, 0, 0, 0),
                                 MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9))

    def text_of(self, cap):
        s = ' '.join(cap['words'])
        return s.lower() if self.plan.get('lowercase', True) else s

    def draw(self, c, t):
        cap = chunk_at(self.plan.get('captions', []), t)
        if not cap:
            return
        txt = self.text_of(cap)
        age = t - cap['s']
        s = 0.5 + 0.62 * min(1, age / 0.09) if age < 0.09 else 1.12 - 0.12 * min(1, (age - 0.09) / 0.08)
        w = self.font.measureText(txt)
        fit = min(1.0, 1080 * MAX_W / max(1, w))
        blob = skia.TextBlob.MakeFromString(txt, self.font)
        c.save()
        c.scale(self.k, self.k)
        c.translate(540, 1920 * Y)
        c.scale(s * fit, s * fit)
        c.drawTextBlob(blob, -w / 2 + 4, 40, self.shadow)
        c.drawTextBlob(blob, -w / 2, 36, self.stroke)
        c.drawTextBlob(blob, -w / 2, 36, self.fill)
        c.restore()
