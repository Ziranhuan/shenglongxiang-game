"""Pillow artwork for the five native chapter-one cooking scenes.

The renderer owns pixels only: it never imports Tk, advances a simulation, or
changes the supplied game.  Coordinates and type sizes are logical 1280 x 720
pixels.  Artwork, fonts and shaped text are rasterised at 2x and cached; a normal
frame copies a cached room and composites small, antialiased sprites at 1x.
Pillow is deliberately imported here, so the caller can retain its Canvas
fallback when importing this optional module raises ImportError.
"""
from __future__ import annotations

import math
import random
from collections import OrderedDict
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

__all__ = ["CookingArt"]

TAU = math.tau
SCALE = 2
SIZE = (1280, 720)
FILLING_PHASE_BUCKETS = 12
PANEL = (90, 44, 1190, 680)
BOARD = (116, 140, 1164, 550)
PAPER = "#f3ebd8"
GOLD = "#d1a44e"
SAGE = "#7c9b7e"
INK = "#1f2421"


def _clamp(value, low=0.0, high=1.0):
    return max(low, min(high, float(value)))


def _rgb(value):
    if isinstance(value, str):
        value = value.lstrip("#")
        return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(value[:3])


def _mix(a, b, amount):
    amount = _clamp(amount)
    return tuple(round(x + (y - x) * amount) for x, y in zip(_rgb(a), _rgb(b)))


def _quant(value, step=.025):
    return round(float(value) / step) * step


def _ellipse_points(cx, cy, rx, ry, angle=0.0, count=48):
    ca, sa = math.cos(angle), math.sin(angle)
    return [(cx + math.cos(i * TAU / count) * rx * ca - math.sin(i * TAU / count) * ry * sa,
             cy + math.cos(i * TAU / count) * rx * sa + math.sin(i * TAU / count) * ry * ca)
            for i in range(count)]


def _quadratic(a, b, c, count=24):
    return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * b[0] + t * t * c[0],
             (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * b[1] + t * t * c[1])
            for t in (i / count for i in range(count + 1))]


class _Painter:
    """Small logical-coordinate facade around a supersampled RGBA image."""

    def __init__(self, size, scale=SCALE):
        self.scale = scale
        self.image = Image.new("RGBA", (round(size[0] * scale), round(size[1] * scale)))
        self.draw = ImageDraw.Draw(self.image)

    def box(self, box):
        return tuple(round(v * self.scale) for v in box)

    def points(self, values):
        return [(round(x * self.scale), round(y * self.scale)) for x, y in values]

    def oval(self, x, y, rx, ry, fill=None, outline=None, width=1):
        self.draw.ellipse(self.box((x - rx, y - ry, x + rx, y + ry)), fill=fill,
                          outline=outline, width=max(1, round(width * self.scale)))

    def rect(self, box, fill, radius=0, outline=None, width=1):
        if radius:
            self.draw.rounded_rectangle(self.box(box), round(radius * self.scale), fill,
                                        outline, width=max(1, round(width * self.scale)))
        else:
            self.draw.rectangle(self.box(box), fill, outline, width=max(1, round(width * self.scale)))

    def polygon(self, points, fill, outline=None, width=1):
        pts = self.points(points)
        self.draw.polygon(pts, fill=fill)
        if outline:
            self.draw.line(pts + [pts[0]], fill=outline,
                           width=max(1, round(width * self.scale)), joint="curve")

    def line(self, points, fill, width=1):
        self.draw.line(self.points(points), fill=fill,
                       width=max(1, round(width * self.scale)), joint="curve")

    def arc(self, x, y, rx, ry, start, end, fill, width=1, dash=None):
        if dash:
            span = max(.02, (dash[0] + dash[1]) / max(1, rx))
            a = start
            while a < end:
                self.arc(x, y, rx, ry, a, min(end, a + dash[0] / max(1, rx)), fill, width)
                a += span
            return
        count = max(8, round(abs(end - start) * max(rx, ry) / 4))
        self.line([(x + math.cos(a) * rx, y + math.sin(a) * ry)
                   for a in (start + (end - start) * i / count for i in range(count + 1))], fill, width)

    def paste(self, sprite, x, y):
        """Paste a logical-size image into this 2x painter."""
        if self.scale != 1:
            sprite = sprite.resize((round(sprite.width * self.scale), round(sprite.height * self.scale)), Image.Resampling.LANCZOS)
        self.image.alpha_composite(sprite, (round(x * self.scale), round(y * self.scale)))

    def finish(self):
        return self.image.resize((round(self.image.width / self.scale), round(self.image.height / self.scale)), Image.Resampling.LANCZOS)


class CookingArt:
    """Render a cooking game snapshot as a 1280x720 RGB :class:`PIL.Image`.

    ``assets_dir`` accepts either the game's ``assets`` directory or its
    ``backgrounds`` directory.  Cache entries are bounded per renderer, and no
    file is written.  A renderer can be reused across all five steps.
    """

    NAMES = {"knead": "和面", "filling": "调馅", "wrapper": "制皮", "pleat": "收褶", "steam": "蒸制开笼"}
    SUBTITLES = {
        "knead": "轻重有度，感受面的脾气。",
        "filling": "顺着一个方向搅，馅才不会散。",
        "wrapper": "中间留骨，边上留路。",
        "pleat": "沿边捏褶，最后收紧口。",
        "steam": "火候急不得。",
    }
    INSTRUCTIONS = {
        "knead": "先添水，再按住面团，松手看它回弹。",
        "filling": "按住两只调料瓶控量，再在碗中顺时针搅。",
        "wrapper": "从面皮边缘向外短推，松手后面皮会转到手边。",
        "pleat": "落馅后沿大圆环顺时针滑捏；抬手可以接着做。",
        "steam": "左右推风门调火；蒸熟后，向上提盖。",
    }
    NOTE_TITLES = {"knead": "手账里的金庭旧照", "filling": "窗外的一段越音",
                   "wrapper": "缺角上的「留一块」", "pleat": "碟子下面的老食单", "steam": "盖沿的篾条"}

    def __init__(self, assets_dir=None):
        module_assets = Path(__file__).resolve().parent / "assets"
        supplied = Path(assets_dir) if assets_dir else module_assets
        self.asset_roots = tuple(dict.fromkeys((supplied, supplied.parent if supplied.name == "backgrounds" else supplied,
                                                module_assets)))
        self._fonts = {}
        self._text_cache = OrderedDict()
        self._sprites = OrderedDict()
        self._last_key = None
        self._last_image = None
        self._gradient_cache = {}
        self._base = self._make_room()

    def _cached(self, key, make, limit=80):
        if key in self._sprites:
            self._sprites.move_to_end(key)
            return self._sprites[key]
        value = make()
        self._sprites[key] = value
        while len(self._sprites) > limit:
            self._sprites.popitem(last=False)
        return value

    def _font(self, size, kind="body"):
        key = (round(size * SCALE), kind)
        if key in self._fonts:
            return self._fonts[key]
        fonts = Path("C:/Windows/Fonts")
        if kind == "title":
            paths = [fonts / "simkai.ttf"]
            paths += [root / "fonts" / "TsukuOldMin_康熙.ttf" for root in self.asset_roots]
            paths += [fonts / "msyh.ttc"]
        else:
            paths = [fonts / ("msyhbd.ttc" if kind == "bold" else "msyh.ttc"), fonts / "simkai.ttf"]
        for candidate in paths:
            if candidate.is_file():
                try:
                    result = ImageFont.truetype(str(candidate), key[0])
                    self._fonts[key] = result
                    return result
                except OSError:
                    pass
        result = ImageFont.load_default(size=key[0])
        self._fonts[key] = result
        return result

    def _width(self, text, size, kind="body"):
        return self._font(size, kind).getlength(str(text)) / SCALE

    def _text(self, text, size=14, color=PAPER, kind="body", max_width=None):
        text = str(text or "")
        if max_width:
            while size > 11 and self._width(text, size, kind) > max_width:
                size -= 1
        key = (text, size, str(color), kind)
        if key in self._text_cache:
            self._text_cache.move_to_end(key)
            return self._text_cache[key]
        font = self._font(size, kind)
        bb = font.getbbox(text or " ")
        width = max(1, math.ceil(font.getlength(text or " ")) + 4 * SCALE)
        height = max(1, bb[3] - bb[1] + 4 * SCALE)
        img = Image.new("RGBA", (width, height))
        ImageDraw.Draw(img).text((2 * SCALE - bb[0], 2 * SCALE - bb[1]), text,
                                 font=font, fill=color)
        img = img.resize((max(1, math.ceil(width / SCALE)), max(1, math.ceil(height / SCALE))), Image.Resampling.LANCZOS)
        self._text_cache[key] = img
        while len(self._text_cache) > 192:
            self._text_cache.popitem(last=False)
        return img

    def _label(self, image, text, x, y, size=14, color=PAPER, kind="body", align="center", max_width=None):
        sprite = self._text(text, size, color, kind, max_width)
        xx = x if align == "left" else x - sprite.width if align == "right" else x - sprite.width / 2
        image.paste(sprite, (round(xx), round(y - sprite.height / 2)), sprite)

    def _wrap(self, text, width, size, kind="body"):
        rows = []
        for paragraph in str(text).split("\n"):
            row = ""
            for ch in paragraph:
                if row and self._width(row + ch, size, kind) > width:
                    rows.append(row)
                    row = ch
                else:
                    row += ch
            rows.append(row)
        return rows

    def _gradient_oval(self, painter, cx, cy, rx, ry, light, dark):
        """Cached radial colour field; an ellipse mask supplies the contour."""
        sx, sy = max(1, round(rx * 2 * SCALE)), max(1, round(ry * 2 * SCALE))
        key = (sx, sy, tuple(_rgb(light)), tuple(_rgb(dark)))
        field = self._gradient_cache.get(key)
        if field is None:
            radial = Image.radial_gradient("L").resize((round(sx * 1.7), round(sy * 1.8)), Image.Resampling.BILINEAR)
            radial = radial.crop((round(sx * .18), round(sy * .32), round(sx * .18) + sx, round(sy * .32) + sy))
            field = ImageOps.colorize(radial, _rgb(light), _rgb(dark)).convert("RGBA")
            mask = Image.new("L", (sx, sy))
            ImageDraw.Draw(mask).ellipse((0, 0, sx - 1, sy - 1), fill=255)
            field.putalpha(mask)
            self._gradient_cache[key] = field
            if len(self._gradient_cache) > 24:
                self._gradient_cache.pop(next(iter(self._gradient_cache)))
        painter.image.alpha_composite(field, (round((cx - rx) * SCALE), round((cy - ry) * SCALE)))

    @staticmethod
    def _shadow(painter, x, y, rx, ry, opacity=95, blur=5):
        sx = round((rx * 2 + blur * 6) * SCALE)
        sy = round((ry * 2 + blur * 6) * SCALE)
        shadow = Image.new("RGBA", (max(1, sx), max(1, sy)))
        ImageDraw.Draw(shadow).ellipse((blur * 3 * SCALE, blur * 3 * SCALE,
                                       (blur * 3 + rx * 2) * SCALE, (blur * 3 + ry * 2) * SCALE),
                                      fill=(13, 23, 16, opacity))
        shadow = shadow.filter(ImageFilter.GaussianBlur(blur * SCALE))
        painter.image.alpha_composite(shadow, (round((x - rx - blur * 3) * SCALE), round((y - ry - blur * 3) * SCALE)))

    @staticmethod
    def _place(image, sprite, x, y, centered=True):
        if centered:
            x -= sprite.width / 2
            y -= sprite.height / 2
        image.paste(sprite, (round(x), round(y)), sprite)

    def _make_room(self):
        p = _Painter(SIZE)
        background = None
        for root in self.asset_roots:
            for filename in (root / "backgrounds" / "shop_interior.png", root / "shop_interior.png"):
                if filename.is_file():
                    try:
                        with Image.open(filename) as source:
                            background = ImageOps.fit(source.convert("RGB"), (2560, 1440), Image.Resampling.LANCZOS)
                        break
                    except (OSError, ValueError):
                        pass
            if background is not None:
                break
        if background is None:
            background = Image.new("RGB", (2560, 1440), "#283129")
        background = ImageEnhance.Brightness(background).enhance(.30)
        background = ImageEnhance.Color(background).enhance(.62)
        p.image = background.convert("RGBA")
        p.draw = ImageDraw.Draw(p.image)
        self._shadow(p, 643, 370, 555, 322, 145, 13)
        p.rect(PANEL, INK, 7, "#58604a", .8)
        # The fine horizontal texture is a wooden chopping board, as in the
        # selected web reference; it does not extend to unrelated UI surfaces.
        x0, y0, x1, y1 = BOARD
        board = Image.new("RGB", ((x1 - x0) * SCALE, (y1 - y0) * SCALE))
        bd = ImageDraw.Draw(board)
        for yy in range(board.height):
            for xx in range(0, board.width, 16):
                amount = .23 * yy / board.height + .77 * xx / board.width
                bd.rectangle((xx, yy, xx + 15, yy), fill=_mix("#5c6249", "#333f30", amount))
        rng = random.Random(19)
        for _ in range(145):
            yy = rng.randrange(board.height)
            offset = rng.choice((-3, -1, 1, 3))
            base = _mix("#46513b", "#647052", rng.random() * .25)
            bd.line((0, yy, board.width, yy + offset), fill=base, width=1)
        for n in range(1, 6):
            yy = round(board.height * n / 6)
            bd.line((0, yy, board.width, yy), fill="#3c4733", width=2)
            bd.line((0, yy + 2, board.width, yy + 2), fill="#5b6247", width=1)
        mask = Image.new("L", board.size)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, board.width - 1, board.height - 1), 5 * SCALE, fill=255)
        p.image.paste(board, (x0 * SCALE, y0 * SCALE), mask)
        p.line(((116, 138), (1164, 138)), "#cec18a", .75)
        return p.finish().convert("RGB")

    def _header(self, image, step, result):
        title = self.NAMES[step] + (" · 工序完成" if result else "")
        self._label(image, "第一章 · 第一笼包子", 92, 22, 12, "#d8c291", "title", "left")
        self._label(image, title, 114, 82, 28, PAPER, "title", "left")
        offset = self._width(title, 28, "title") + 24
        number = list(self.NAMES).index(step) + 1
        self._label(image, "第%d步 / 共5步" % number, 116 + offset, 83, 13, "#aaa996", align="left")
        self._label(image, "外公批注 · " + self.SUBTITLES[step], 116, 119, 15, "#c9bd9f", "title", "left")
        notebook = self._cached(("notebook",), lambda: self._button_sprite(102, 38, "厨房见闻", False, notebook=True))
        self._place(image, notebook, 1062, 66, False)

    def _button_sprite(self, width, height, label, primary=False, notebook=False):
        p = _Painter((width, height))
        if notebook:
            p.rect((.5, .5, width - .5, height - .5), INK, 3, "#727357", .8)
            text = self._text(label, 12, "#ddd6bd", "title", width - 12)
        else:
            p.rect((.5, .5, width - .5, height - .5), "#946822" if primary else "#7a541a", 5,
                   "#bb9652" if primary else None, .7)
            text = self._text(label, 14, "#fff4da", "bold", width - 20)
        # Paste the 2x text source at its native size through one resample only.
        p.paste(text, (width - text.width) / 2, (height - text.height) / 2)
        return p.finish()

    def _controls(self, image, controls):
        for control in controls:
            try:
                x, y, w, h = control["box"]
                label = str(control.get("label", ""))
                primary = bool(control.get("primary", False))
            except (KeyError, TypeError, ValueError):
                continue
            sprite = self._cached(("button", round(w), round(h), label, primary),
                                  lambda: self._button_sprite(round(w), round(h), label, primary))
            self._place(image, sprite, x, y, False)

    def _guide(self, image, cx, cy, radius, start, length=.82, strong=False):
        p = _Painter((radius * 2 + 54, radius * 2 + 54))
        c = radius + 27
        p.arc(c, c, radius, radius, start, start + length,
              (237, 214, 153, 220 if strong else 170), 1.4, (4, 6))
        angle = start + length
        x, y = c + math.cos(angle) * radius, c + math.sin(angle) * radius
        tangent = angle + math.pi / 2
        p.line(((x - math.cos(tangent - .65) * 7, y - math.sin(tangent - .65) * 7),
                (x, y), (x - math.cos(tangent + .65) * 7, y - math.sin(tangent + .65) * 7)),
               (237, 214, 153, 210), 1.3)
        self._place(image, p.finish(), cx, cy)

    def _tool_sprite(self, kind, held=False):
        def build():
            p = _Painter((120, 120))
            x, y = 60, 60
            self._shadow(p, x + 2, y + 16, 29, 9, 65, 3)
            if kind in ("soy", "wine"):
                dark = kind == "soy"
                p.rect((x - 10, y - 47, x + 10, y - 22), "#d7ccaf", 3)
                p.rect((x - 20, y - 30, x + 20, y + 28), "#d9d0ad" if dark else "#a8b995", 7)
                p.rect((x - 16, y - 26, x - 11, y + 21), "#e9dfbd" if dark else "#c9d2b0", 3)
                p.rect((x + 13, y - 23, x + 17, y + 21), "#b7ab88" if dark else "#879d7b", 2)
                if held:
                    p.oval(x, y - 47, 9, 2, "#553b29" if dark else "#677150", "#e8dfbb", 1)
                else:
                    p.rect((x - 13, y - 50, x + 13, y - 41), "#b84738" if dark else "#928052", 2)
                    p.line(((x - 11, y - 48), (x + 10, y - 48)), "#ce7760" if dark else "#ac996b", 1)
                p.rect((x - 14, y - 13, x + 14, y + 16), "#b84738" if dark else "#e8d3a0", 2)
                word = self._text("酱" if dark else "酒", 20, PAPER if dark else "#354231", "title")
                p.paste(word, x - word.width / 2, y - word.height / 2 + 1)
            elif kind == "water":
                p.line(((x + 19, y + 2), (x + 50, y - 18)), "#907e57", 8)
                p.line(((x + 21, y), (x + 49, y - 20)), "#d0be91", 6)
                self._gradient_oval(p, x, y, 31, 23, "#eee9d0", "#b7c5a8")
                p.oval(x, y - 1, 25, 17, "#83aaa1", "#688d80", 1)
                p.arc(x - 2, y - 1, 22, 13, math.pi, math.pi * 1.55, "#b9d6c3", 2)
            elif kind in ("flour", "patch"):
                p.oval(x, y + 3, 35, 22, "#a3956c", "#d8ca9e", 2)
                p.oval(x, y - 1, 31, 19, "#d5cba9", "#ece4c8", 2)
                if kind == "patch":
                    self._gradient_oval(p, x - 1, y - 4, 23, 13, "#fff5da", "#d8c49b")
                    p.arc(x - 1, y - 4, 19, 10, .2, 2.2, "#e3d0aa", .8)
                else:
                    p.polygon(((x - 25, y + 3), (x - 20, y - 10), (x - 8, y - 18),
                               (x + 5, y - 19), (x + 18, y - 9), (x + 26, y + 5)), "#f3ebd8")
                    for i in range(9):
                        p.oval(x - 23 + i * 5.6, y + 4, 1.3, .5, "#bfb798")
            elif kind == "meat":
                self._gradient_oval(p, x, y, 31, 23, "#fbf4df", "#d4d2b3")
                p.oval(x, y - 1, 26, 17, "#eee6ca", "#aeb99a", .8)
                for i in range(10):
                    a = i * 2.4
                    xx, yy = x + math.cos(a) * (7 + i % 3 * 3), y + math.sin(a) * (5 + i % 2 * 3)
                    p.polygon(_ellipse_points(xx, yy, 9, 5, a, 14), "#cf9a81" if i % 3 else "#bd806a")
                p.oval(x - 3, y - 1, 7, 3, "#e7b89b")
            sprite = p.finish()
            if held and kind in ("soy", "wine"):
                angle = self._bottle_pose(kind, True)[2]
                return sprite.rotate(-math.degrees(angle), Image.Resampling.BICUBIC, expand=True)
            return sprite.rotate(10, Image.Resampling.BICUBIC) if held else sprite
        return self._cached(("tool", kind, bool(held)), build)

    def _tool(self, image, kind, x, y, pointer=None, hint=False, amount=None):
        held = bool(pointer and pointer.get("kind") == kind and pointer.get("held"))
        px, py = self._bottle_pose(kind, held)[:2] if kind in ("soy", "wine") else (x, y)
        self._place(image, self._tool_sprite(kind, held), px, py)
        labels = {"water": "水", "flour": "面粉", "soy": "酱油", "wine": "料酒", "meat": "添肉", "patch": "贴补"}
        self._label(image, labels[kind], x, y + 44, 13, "#eee5cc", "title")
        if amount is not None:
            d = ImageDraw.Draw(image)
            d.rounded_rectangle((x + 34, y - 27, x + 37, y + 25), 1, fill="#273625")
            top = y + 25 - 52 * _clamp(amount / 1.2)
            if top < y + 25:
                d.rectangle((x + 34, top, x + 37, y + 25), fill=GOLD)
            for target in ((.42, .58) if kind == "soy" else (.40, .65)):
                yy = y + 25 - 52 * target / 1.2
                d.line((x + 29, yy, x + 42, yy), fill="#e1d8b7", width=1)
        if hint and not pointer:
            marker = self._cached(("tool-hint",), self._tool_hint)
            self._place(image, marker, x, y - 6)

    @staticmethod
    def _tool_hint():
        p = _Painter((96, 96))
        p.arc(48, 48, 43, 42, 0, TAU, (225, 200, 128, 105), 1, (3, 6))
        return p.finish()

    def _dough(self, image, game, b, local, pointer):
        elapsed = float(local.get("elapsed", 0))
        held = bool(pointer and pointer.get("kind") == "press")
        press = _clamp((elapsed - pointer.get("at", elapsed)) / .65) if held else 0
        bounce = float(getattr(game, "bounce", 0))
        elastic = math.sin(bounce * 10) * bounce * .04
        balance = float(b.get("doughBalance", -.35))
        smooth = _clamp(b.get("doughSmooth", 0))
        rx = 114 * (1 + press * .18 + elastic + max(balance, 0) * .06)
        ry = 85 * (1 - press * .18 - elastic)
        def build():
            p = _Painter((360, 290))
            cx, cy = 180, 135
            self._shadow(p, cx + 2, cy + 52, rx * .95, 29, 95, 7)
            self._gradient_oval(p, cx, cy, rx, ry, "#fff5db", "#c7b38b")
            # Broken-up pores and short fissures express dry or rough dough;
            # corrected material does not retain its earlier failure markings.
            rng = random.Random(83)
            for _ in range(round(17 * (1 - smooth))):
                a, rr = rng.random() * TAU, math.sqrt(rng.random()) * .72
                p.oval(cx + math.cos(a) * rx * rr, cy + math.sin(a) * ry * rr,
                       1.8 + rng.random() * 1.7, .8, "#d1bd96")
            if balance < -.10:
                for i in range(7):
                    a = i * .89
                    x, y = cx + math.cos(a) * rx * .60, cy + math.sin(a) * ry * .57
                    p.line(((x - 5, y - 4), (x - 1, y), (x - 3, y + 5)), "#c1ac82", .85)
            if balance > .20:
                p.line(_quadratic((cx + rx * .27, cy + ry * .70), (cx + rx, cy + ry * 1.25),
                                  (cx + rx * .87, cy + ry * .25)), "#dfcca6", 4)
            if press:
                p.oval(cx, cy - 8, rx * .30 * press, ry * .18 * press, "#d4bf99")
                p.arc(cx, cy - 8, rx * .30 * press, ry * .18 * press, .1, 2.8, "#e3cfaa", 1)
            return p.finish()
        sprite = self._cached(("dough", round(rx), round(ry), _quant(balance, .04), _quant(smooth, .1), _quant(press, .08)), build)
        self._place(image, sprite, 640, 326 + 10)
        count = len(local.get("presses", ()))
        d = ImageDraw.Draw(image)
        for i in range(3):
            x = 640 + (i - 1) * 22
            d.ellipse((x - 3.5, 446, x + 3.5, 453), fill=GOLD if i < count else "#79816a")
        if count < 3 and not pointer:
            self._guide(image, 640, 326, 16, -.6, 2.5)
        self._label(image, "面团有些黏手" if balance > .25 else "面团有些干" if balance < -.25 else "不粘，不干，刚刚好",
                    640, 489, 13, "#e7d8ae", "title")
        self._tool(image, "water", 378, 474, pointer, balance < -.1)
        self._tool(image, "flour", 902, 474, pointer, balance > .1)

    def _bowl(self):
        def build():
            p = _Painter((322, 322))
            self._shadow(p, 163, 172, 136, 130, 100, 5)
            self._gradient_oval(p, 161, 161, 136, 134, "#92a98d", "#58745c")
            self._gradient_oval(p, 161, 160, 132, 130, "#fff9e7", "#d8d8ba")
            p.oval(161, 159, 121, 119, "#b5bb98")
            p.arc(161, 160, 130, 128, math.pi * 1.02, math.pi * 1.90, "#ffffed", 1.2)
            p.arc(161, 163, 124, 122, .3, 2.8, "#a4b18b", 1)
            return p.finish()
        return self._cached(("bowl",), build)

    def _filling_texture(self, soy, wine, bind, swirl=0.0, squash=0.0):
        phase = float(swirl) % TAU
        phase_bucket = round(phase * FILLING_PHASE_BUCKETS / TAU) % FILLING_PHASE_BUCKETS
        phase = phase_bucket * TAU / FILLING_PHASE_BUCKETS
        def build():
            p = _Painter((240, 240))
            cx = cy = 120
            color = _mix("#d49d87", "#80583f", soy / .9)
            self._gradient_oval(p, cx, cy, 113, 111, _mix(color, "#e8bba2", .18), _mix(color, "#724f3e", .14))
            rng = random.Random(7281)
            for _ in range(155):
                base_a = rng.random() * TAU
                radial = math.sqrt(rng.random()) * .84
                size = 3 + rng.random() * 4.5
                tone = rng.random()
                free_a = base_a + phase * (.25 + .7 * radial)
                bound_a = base_a + phase * .7
                angle = free_a * (1 - bind) + bound_a * bind
                rr = radial * (1 - bind * .09)
                jitter = (1 - bind) * math.sin(phase * 1.7 + base_a * 3) * float(squash) * 2
                x = cx + math.cos(angle) * rr * 107 + jitter
                y = cy + math.sin(angle) * rr * 103
                shade = _mix("#e7b29b" if tone > .65 else "#b97863", "#77523d" if soy > .75 else "#a66d58", soy * .55 + tone * .26)
                p.polygon(_ellipse_points(x, y, size, size * (.42 + tone * .20), angle + bind * .8, 16), shade)
                if tone > .7:
                    p.line(((x - size * .4, y - size * .28), (x + size * .4, y - size * .2)), "#f6d8ba66", max(.5, size * .16))
            if bind > .17:
                for i in range(9):
                    angle = i * TAU / 9 + phase * .55
                    radius = 24 + i * 8
                    p.arc(cx, cy, radius, radius * .97, angle, angle + 1.3 + bind * .75,
                          _mix(color, "#f8d7ae", .10 + bind * .30), 1.3)
            for i in range(24):
                base_a = i * 2.4
                radius = math.sqrt((i + .5) / 24) * 104
                angle = base_a + phase * (.3 + .4 * bind)
                x, y = cx + math.cos(angle) * radius, cy + math.sin(angle) * radius * .95
                p.line(((x, y), (x + 3, y - 3)), "#71824b", 2.2)
            if wine > .65:
                shimmer = .5 + .5 * math.sin(phase * .8)
                p.arc(cx, cy, 114, 110, .1 + shimmer * .25, 2.2 + shimmer * .25, "#d2b67e", 2 + shimmer)
            return p.finish()
        key = ("filling-texture", _quant(soy, .025), _quant(wine, .05), _quant(bind, .12), phase_bucket)
        texture = self._cached(key, build, limit=220)
        if abs(squash) > .01:
            texture = texture.resize((round(texture.width * (1 + min(.018, squash * .012))),
                                      round(texture.height * (1 - min(.015, squash * .01)))), Image.Resampling.BICUBIC)
        return texture

    def _filling(self, image, game, b, local, pointer, result=False):
        soy, wine = (float(b.get(k, 0)) for k in ("soyDose", "wineDose"))
        bind = _clamp(local.get("displayBind", b.get("fillingBind", 0)))
        swirl = float(local.get("swirl", 0))
        squash = _clamp(local.get("bowlSquash", 0))
        bowl = self._bowl()
        if squash > .01:
            bowl = bowl.resize((round(bowl.width * (1 + squash * .008)),
                                round(bowl.height * (1 - squash * .006))), Image.Resampling.BICUBIC)
        self._place(image, bowl, 640, 326)
        texture = self._filling_texture(soy, wine, bind, swirl, squash)
        self._place(image, texture, 640, 326)
        if not pointer and soy > .15 and wine > .15 and not result and bind < .98:
            self._guide(image, 640, 326, 84, float(local.get("elapsed", 0)) * .75, 1.9)
        self._tool(image, "soy", 378, 474, pointer, soy < .42, soy)
        self._tool(image, "wine", 902, 474, pointer, soy >= .2 and wine < .4, wine)
        self._tool(image, "meat", 640, 474, pointer, soy > .78 or wine > .85)
        px, py = (pointer.get("x", 674), pointer.get("y", 342)) if pointer and pointer.get("kind") == "stir" else (674 + math.cos(swirl) * 10, 342 + math.sin(swirl) * 7)
        overlay = Image.new("RGBA", SIZE)
        od = ImageDraw.Draw(overlay)
        for i in range(2):
            offset = i * 7
            od.line((px + offset + 1, py + 1, 774 + offset + 1, 492 + 1), fill=(18, 27, 17, 100), width=4)
            od.line((px + offset, py, 774 + offset, 492), fill="#c9ad75", width=3)
            od.line((px + offset, py, 773 + offset, 492), fill="#e2c88d", width=1)
        image.paste(overlay, (0, 0), overlay)
        if pointer and pointer.get("held") and pointer.get("kind") in ("soy", "wine"):
            self._pour(image, pointer["kind"])

    @staticmethod
    def _bottle_pose(kind, held=False):
        side = -1 if kind == "soy" else 1
        landing = (640 + side * 70, 304)
        if not held:
            return (378 if kind == "soy" else 902), 474, 0.0, landing
        # Native bottles sit on opposite sides; each neck turns toward the bowl.
        angle = -side * .95
        mouth = (landing[0] + side * 36, landing[1] - 65)
        return mouth[0] - math.sin(angle) * 47, mouth[1] + math.cos(angle) * 47, angle, landing

    def _pour(self, image, kind):
        p = _Painter((1048, 410))
        x, y, angle, landing = self._bottle_pose(kind, True)
        start = (x + math.sin(angle) * 47 - 116, y - math.cos(angle) * 47 - 140)
        end = (landing[0] - 116, landing[1] - 140)
        points = _quadratic(start, (start[0] + (end[0] - start[0]) * .35, start[1] + 12), end)
        p.line(points, "#795138" if kind == "soy" else "#d6c494", 2.4)
        self._place(image, p.finish(), 116, 140, False)

    def _rolling_pin(self, angle=0):
        def build():
            p = _Painter((226, 54))
            p.line(((14, 30), (212, 30)), "#7e6444", 9)
            p.line(((14, 27), (212, 27)), "#b49463", 8)
            p.rect((39, 13, 187, 40), "#ad8b58", 11)
            p.rect((41, 12, 185, 34), "#c3a575", 9)
            p.line(((49, 17), (178, 17)), "#debd84", 2)
            p.line(((49, 34), (177, 34)), "#987a50", 1)
            for j in range(3):
                y = 21 + j * 4
                p.line(((54, y), (97, y + 1), (159, y)), "#b69764", .5)
            return p.finish()
        pin = self._cached(("rolling-pin",), build)
        return pin.rotate(-math.degrees(angle), Image.Resampling.BICUBIC, expand=True) if angle else pin

    def _wrapper(self, image, game, h, local, pointer, result=False):
        edges = tuple(float(v) for v in h.get("wrapperEdge", [1] * 8))
        holes = tuple((float(v.get("angle", 0)), float(v.get("size", .08)), bool(v.get("patched"))) for v in h.get("wrapperHoles", ()))
        rotation = float(local.get("rotation", 0))
        def build():
            p = _Painter((360, 350))
            cx, cy, r = 180, 175, 136
            self._shadow(p, cx + 2, cy + 12, 121, 109, 65, 4)
            points = []
            for i in range(121):
                a = i / 120 * TAU
                sector = (a - rotation + math.pi / 2) / TAU * 8
                lower = math.floor(sector)
                fraction = sector - lower
                # Interpolate adjacent sector centres without overshoot.  The
                # zero-slope endpoints remove false notches; genuine holes
                # remain separate geometry below, at their recorded angles.
                blend = fraction * fraction * (3 - 2 * fraction)
                thickness = edges[lower % 8] * (1 - blend) + edges[(lower + 1) % 8] * blend
                radius = r * (.80 + (1 - thickness) * .13)
                points.append((cx + math.cos(a) * radius, cy + math.sin(a) * radius * .96))
            p.polygon(points, "#ecddbc", "#fff3d7", 1.4)
            self._gradient_oval(p, cx - 2, cy - 3, 83, 79, "#f8e9c9", "#ecdcba")
            p.oval(cx, cy, 49, 47, None, "#e3d0a8", .6)
            for index, thickness in enumerate(edges):
                if thickness < .40:
                    a = -math.pi / 2 + index * TAU / 8 + rotation
                    p.arc(cx, cy, 121, 116, a - .22, a + .22, "#c9bf9d", 2)
            for angle, size, patched in holes:
                a = angle + rotation
                x, y = cx + math.cos(a) * 107, cy + math.sin(a) * 102
                p.oval(x, y, max(7, 136 * size), max(5, 96 * size), "#f1e3c7" if patched else "#495139", "#c5b18b" if patched else "#bda67b", 1)
                if patched:
                    p.arc(x, y, 7, 4, .1, 2.5, "#e7d3ad", .7)
            return p.finish()
        key = ("wrapper", tuple(round(v, 3) for v in edges), holes, round(rotation, 2))
        self._place(image, self._cached(key, build), 640, 326)
        # Cross-section is a thin profile of the actual skin, not a numeric bar.
        profile = self._cached(("skin-profile",), self._skin_profile)
        self._place(image, profile, 640, 172)
        self._label(image, "中间留骨，边上留路", 640, 199, 13, "#e6d6af", "title")
        if not result:
            if pointer and pointer.get("kind") == "roll":
                angle = float(pointer.get("angle", -math.pi / 2))
                travel = max(0, float(pointer.get("maxd", 0))) * 136
                px = 640 + math.cos(angle) * (88 + travel * .4)
                py = 326 + math.sin(angle) * (88 + travel * .4)
                self._place(image, self._rolling_pin(angle + math.pi / 2), px, py)
            else:
                self._place(image, self._rolling_pin(), 640, 236)
        self._label(image, "这张皮，已经能兜住一口馅" if local.get("sectors", 0) >= 8 else "短短一推，松手转皮",
                    640, 490, 13, "#e8dcc1", "title")
        if holes:
            self._tool(image, "patch", 902, 474, pointer, any(not p for _, _, p in holes))

    @staticmethod
    def _skin_profile():
        p = _Painter((300, 28))
        top = _quadratic((15, 17), (150, -2), (285, 17))
        bottom = list(reversed(_quadratic((15, 21), (150, 12), (285, 21))))
        p.polygon(top + bottom, "#f0e3c5", "#d5c3a1", .7)
        return p.finish()

    def _pleat(self, image, game, b, h, local, pointer, result=False):
        count = min(22, max(0, int(local.get("pleats", 0))))
        progress = _clamp(float(local.get("frontier", count / 22 * TAU)) / TAU)
        if result:
            progress = 1
        closed = tuple(h.get("pleatClosed", [0] * 22))
        filled = bool(local.get("filled", False))
        start = local.get("startAngle")
        start = -math.pi / 2 if start is None else float(start)
        evenness = _clamp(h.get("pleatEvenness", .8))
        seal = float(h.get("seal", 0))
        soy = float(b.get("soyDose", .5))
        def build():
            p = _Painter((360, 360))
            cx = cy = 180
            radius = 136 * (.86 - progress * .025)
            height = radius * .79
            self._shadow(p, cx + 2, cy + height * .64, radius * .86, height * .20, 82, 5)
            # A domed bao stays full while the crown gathers; pleats never
            # stretch across the whole skin like spokes on a flat wrapper.
            skin = _quadratic((cx - radius * .77, cy + height * .26),
                              (cx - radius * 1.0, cy - height * .12),
                              (cx - radius * .14, cy - height * .91), 18)
            skin += _quadratic((cx - radius * .14, cy - height * .91),
                               (cx + radius * .55, cy - height * 1.0),
                               (cx + radius * .78, cy + height * .24), 18)[1:]
            skin += _quadratic((cx + radius * .78, cy + height * .24),
                               (cx + radius * .61, cy + height * .77),
                               (cx, cy + height * .78), 16)[1:]
            skin += _quadratic((cx, cy + height * .78),
                               (cx - radius * .55, cy + height * .72),
                               (cx - radius * .77, cy + height * .26), 14)[1:]
            p.polygon(skin, "#ead9b7", "#fff4dc", 1.2)
            self._gradient_oval(p, cx - radius * .08, cy - height * .28,
                                radius * .69, height * .64, "#fff8e6", "#c9af80")
            if filled and progress < .63:
                opening = _clamp(1 - progress / .72)
                middle = radius * (.25 * opening + .025)
                p.oval(cx, cy + height * .08, middle, middle * .70,
                       _mix("#cf8e7b", "#855d4b", soy / .9))
                rng = random.Random(7281)
                for i in range(round(8 * opening)):
                    a = rng.random() * TAU
                    rr = middle * math.sqrt(rng.random()) * .68
                    p.oval(cx + math.cos(a) * rr, cy + height * .08 + math.sin(a) * rr * .62,
                           max(1, radius * .018), max(.7, radius * .012),
                           "#75804f" if i % 4 == 0 else "#dda88f")
            for i in range(count):
                a = start + i * TAU / 22
                if i >= len(closed):
                    continue
                if not closed[i]:
                    leak = .50
                    p.oval(cx + math.cos(a) * radius * leak,
                           cy + math.sin(a) * height * leak, 5.5, 3.8,
                           _mix("#cf8e7b", "#855d4b", soy / .9), "#a65c49", .7)
                    continue
                jitter = (1 - evenness) * math.sin(i * 3.1) * .09
                knot_y = cy - height * .46
                begin = (cx + math.cos(a) * radius * .055,
                         knot_y + math.sin(a) * radius * .035)
                edge = (cx + math.cos(a + jitter) * radius * .39,
                        cy + math.sin(a + jitter) * height * .32)
                control = (cx + math.cos(a + .055 + jitter) * radius * .22,
                           cy - height * .10 + math.sin(a + .055 + jitter) * height * .17)
                pulse = float(local.get("pleatPulse", [0] * 22)[i]) if i < len(local.get("pleatPulse", ())) else 0
                p.line(_quadratic(begin, control, edge), "#92754f", 1.35 + pulse * .45)
                p.line(_quadratic((begin[0] - .8, begin[1] - .8),
                                  (control[0] - .8, control[1] - .8),
                                  (edge[0] - .8, edge[1] - .8)), "#fff4d7", .8 + pulse * .2)
            if progress >= .999:
                knot_y = cy - height * .46
                self._gradient_oval(p, cx, knot_y, radius * .105, height * .083, "#fff8e6", "#cdb58b")
                if seal < .65 and filled:
                    p.oval(cx, knot_y + 3, 4.5, 3, "#9d7351")
                p.arc(cx, knot_y, radius * .064, height * .045, .1, 2.6, "#dfc69a", .8)
            return p.finish()
        pulses = tuple(round(float(v) * 5) for v in local.get("pleatPulse", ()))
        key = ("pleat", count, round(progress, 3), closed, filled, round(start, 2),
               _quant(evenness, .1), seal, _quant(soy, .05), pulses)
        self._place(image, self._cached(key, build), 640, 326)
        if not filled:
            spoon = self._cached(("filled-spoon",), self._filled_spoon)
            self._place(image, spoon, 707, 266)
            self._label(image, "落一勺馅", 640, 491, 14, "#eadfc3", "title")
        elif progress < .999:
            self._guide(image, 640, 326, 136, start + progress * TAU, .84, True)
            ring = self._cached(("pleat-track",), self._pleat_track)
            self._place(image, ring, 640, 326)
            self._label(image, "点一下，捏起一段" if local.get("tapMode") else "沿着亮起的这一段，慢慢接着捏",
                        640, 492, 13, "#e8dcc1", "title")
        elif not result:
            if not pointer:
                self._guide(image, 640, 326, 23, -.8, 2.6, True)
            self._label(image, "按住中心，拧好封口", 640, 492, 14, "#eadfc3", "title")

    @staticmethod
    def _pleat_track():
        p = _Painter((334, 334))
        p.arc(167, 167, 136, 136, 0, TAU, (229, 216, 172, 24), 30)
        p.arc(167, 167, 136, 136, 0, TAU, (229, 216, 172, 45), .7)
        return p.finish()

    @staticmethod
    def _filled_spoon():
        p = _Painter((140, 90))
        p.line(((70, 48), (128, 9)), "#92764c", 8)
        p.line(((70, 45), (128, 7)), "#c5a676", 6)
        p.oval(54, 54, 26, 18, "#c5a676", "#dec28a", 1)
        for i in range(9):
            a = i * 2.4
            p.oval(54 + math.cos(a) * 14, 53 + math.sin(a) * 8, 7, 4, "#d29c82" if i % 2 else "#bb806b")
        return p.finish()

    def _bun(self, radius, batch, hero, index=0, collapse=0, bite=False):
        radius = float(radius)
        balance = float(batch.get("doughBalance", 0))
        smooth = _clamp(batch.get("doughSmooth", .8))
        soy = float(batch.get("soyDose", .5))
        wine = float(batch.get("wineDose", .5))
        bind = _clamp(batch.get("fillingBind", .8))
        warm = float(batch.get("steamWarmRatio", .75))
        closed = tuple(hero.get("pleatClosed", [1] * 22)) if index == 0 else (1,) * 22
        holes = tuple((float(v.get("angle", 0)), float(v.get("size", .08)), bool(v.get("patched"))) for v in hero.get("wrapperHoles", ())) if index == 0 else ()
        edges = tuple(hero.get("wrapperEdge", [.5] * 8)) if index == 0 else (.5,) * 8
        seal = float(hero.get("seal", 1)) if index == 0 else 1
        evenness = float(hero.get("pleatEvenness", .85)) if index == 0 else .85
        start = hero.get("pleatStartAngle", -math.pi / 2)
        start = -math.pi / 2 if start is None else float(start)
        key = ("bun", radius, _quant(balance, .05), _quant(smooth, .1), _quant(soy, .05), _quant(wine, .1),
               _quant(bind, .1), _quant(warm, .1), closed, holes, tuple(round(e, 2) for e in edges),
               _quant(seal, .1), _quant(evenness, .1), round(start, 2), index, _quant(collapse, .05), bool(bite))
        def build():
            side = round(radius * 3.2 + 16)
            p = _Painter((side, side))
            cx = cy = side / 2
            rx = radius * (1 + max(balance, 0) * .1)
            lift = .84 + .16 * _clamp(warm / .75)
            ry = radius * .92 * lift * (1 - .45 * collapse)
            self._shadow(p, cx + 1, cy + 5, rx * 1.02, ry * .97, 75, max(1, radius * .05))
            self._gradient_oval(p, cx, cy, rx, ry, "#fff9e9", _mix("#dfd0af", "#cfba95", 1 - smooth))
            rng = random.Random(237 + index)
            for _ in range(round(4 + (1 - smooth) * 10)):
                a, rr = rng.random() * TAU, rng.random() * .8
                p.oval(cx + math.cos(a) * rx * rr, cy + math.sin(a) * ry * rr,
                       radius * .026, radius * .018, "#d5c5a2")
            for i in range(22):
                a = start + i * TAU / 22
                if i < len(closed) and not closed[i]:
                    p.oval(cx + math.cos(a) * rx * .50, cy + math.sin(a) * ry * .50,
                           radius * .037, radius * .028,
                           _mix("#cf8e7b", "#855d4b", soy / .9), "#a85843", .7)
                    continue
                jitter = (1 - evenness) * math.sin(i * 3.1) * .035
                knot_y = cy - ry * .46
                inner = (cx + math.cos(a + jitter) * rx * .055,
                         knot_y + math.sin(a + jitter) * ry * .035)
                control = (cx + math.cos(a + .055 + jitter) * rx * .22,
                           cy - ry * .10 + math.sin(a + .055 + jitter) * ry * .17)
                edge = (cx + math.cos(a + jitter) * rx * .39,
                        cy + math.sin(a + jitter) * ry * .32)
                p.line(_quadratic(inner, control, edge, 12), "#92754f", max(.6, radius * .017))
                p.line(_quadratic((inner[0] - .7, inner[1] - .5), (control[0] - .7, control[1] - .5),
                                  (edge[0] - .7, edge[1] - .5), 12), "#fff7df", max(.5, radius * .011))
            p.oval(cx, cy - ry * .46, radius * .13, ry * .10,
                   _mix("#cf8e7b", "#855d4b", soy / .9) if seal < .85 else "#e8d6b5")
            if index == 0:
                for sector, thickness in enumerate(edges):
                    if thickness > .65:
                        a = sector * TAU / 8
                        p.arc(cx, cy, rx * .86, ry * .84, a - .14, a + .14, "#d1ba8e", max(.7, radius * .04))
                for angle, size, patched in holes:
                    hx, hy = cx + math.cos(angle) * rx * .71, cy + math.sin(angle) * ry * .72
                    p.oval(hx, hy, radius * max(.055, size), radius * max(.04, size * .7),
                           "#eee0c3" if patched else _mix("#cf8e7b", "#855d4b", soy / .9),
                           "#c9b68b" if patched else "#bea77b", max(.5, radius * .018))
            if balance < -.10:
                for i in range(6):
                    a = i * .9
                    p.line(((cx + math.cos(a) * rx * .68, cy + math.sin(a) * ry * .64),
                            (cx + math.cos(a + .12) * rx * .81, cy + math.sin(a + .12) * ry * .80)),
                           "#bdac87", max(.5, radius * .014))
            if bite:
                p.oval(cx, cy + ry * .37, rx * .66, ry * .48, "#ecd9ad", "#dcc59a", max(.5, radius * .015))
                p.oval(cx, cy + ry * .37, rx * .54, ry * .35, _mix("#cf8e7b", "#855d4b", soy / .9))
                rng = random.Random(7281)
                for i in range(23):
                    a, rr = rng.random() * TAU, math.sqrt(rng.random()) * .47
                    x = cx + math.cos(a) * rx * rr
                    y = cy + ry * .37 + math.sin(a) * ry * rr * .58
                    p.oval(x, y, radius * (.045 + (1 - bind) * .022), radius * .032,
                           "#6b7c49" if i % 4 == 0 else _mix("#d79f88", "#885c44", soy * .7))
                if wine > .65:
                    p.oval(cx, cy + ry * .58, rx * .34, ry * .026, "#d6b77a")
            return p.finish()
        return self._cached(key, build)

    def _basket(self, batch, hero, tasted=False):
        closed = tuple(hero.get("pleatClosed", [1] * 22))
        holes = [h for h in hero.get("wrapperHoles", ()) if not h.get("patched")]
        missing = closed.count(0)
        weak = max(_clamp(sum(h.get("size", 0) for h in holes) / .12), _clamp(missing / 3))
        heat = float(batch.get("steamHeatStress", 0))
        risks = [heat * (.65 + (.25 * weak if i == 0 else 0) + .1 * max(0, float(batch.get("doughBalance", 0)))) for i in range(6)]
        collapsed = sorted((i for i in range(6) if risks[i] >= .55), key=lambda i: (-risks[i], i))[:2]
        surface = self._cached(("basket-surface",), self._basket_surface).copy()
        radius = 141
        for i in range(5):
            a = -math.pi / 2 + i * TAU / 5
            index = i + 1
            collapse = _clamp((risks[index] - .55) / .45, .2, .7) if index in collapsed else 0
            bun = self._bun(radius * .255, batch, hero, index, collapse)
            self._place(surface, bun, 180 + math.cos(a) * radius * .57, 180 + math.sin(a) * radius * .57)
        collapse = _clamp((risks[0] - .55) / .45, .2, .7) if 0 in collapsed else 0
        self._place(surface, self._bun(radius * .30, batch, hero, 0, collapse, tasted), 180, 184)
        return surface, collapse

    def _basket_surface(self):
        p = _Painter((360, 360))
        cx = cy = 180
        r = 141
        self._shadow(p, cx + 2, cy + 8, r * 1.03, r * .99, 115, 5)
        self._gradient_oval(p, cx, cy, r, r, "#d3b477", "#9f7847")
        p.oval(cx, cy, r * .95, r * .95, None, "#e2c28b", 4)
        p.oval(cx, cy, r * .90, r * .90, "#79613d", "#b48c54", 2)
        weave = Image.new("RGBA", p.image.size)
        wd = ImageDraw.Draw(weave)
        mask = Image.new("L", p.image.size)
        ImageDraw.Draw(mask).ellipse(p.box((cx - r * .885, cy - r * .885, cx + r * .885, cy + r * .885)), fill=255)
        for i in range(-12, 13):
            pos = i * r * .085
            wd.line(p.points(((cx - r, cy + pos), (cx + r, cy + pos))), fill="#b4935e", width=3)
            wd.line(p.points(((cx + pos, cy - r), (cx + pos, cy + r))), fill="#b99f6e", width=2)
        p.image.paste(weave, (0, 0), ImageChops_multiply_alpha(weave, mask))
        p.oval(cx, cy, r * .905, r * .905, None, "#d2ad72", 2)
        p.oval(cx, cy - 1, r * .985, r * .985, None, "#d9b77e", 1)
        return p.finish()

    def _lid(self):
        def build():
            p = _Painter((360, 270))
            cx, cy, r = 180, 110, 136
            self._shadow(p, cx + 2, cy + 90, 133, 24, 100, 6)
            p.oval(cx, cy + 75, r * .96, r * .24, "#7b5a33")
            p.rect((cx - r * .92, cy + 7, cx + r * .92, cy + 71), "#9c7847", 9)
            for i in range(8):
                y = cy + 14 + i * 7
                p.line(((cx - r * .90, y), (cx + r * .90, y)), "#c19b60" if i % 2 else "#b18b52", 1.1)
            self._gradient_oval(p, cx, cy, r, r * .55, "#cfaf75", "#9a7645")
            weave = Image.new("RGBA", p.image.size)
            wd = ImageDraw.Draw(weave)
            mask = Image.new("L", p.image.size)
            ImageDraw.Draw(mask).ellipse(p.box((cx - r * .94, cy - r * .50, cx + r * .94, cy + r * .50)), fill=255)
            for i in range(-18, 19):
                wd.line(p.points(((cx - r, cy + i * 8), (cx + r, cy + i * 8))), fill="#d1b279", width=3)
                wd.line(p.points(((cx + i * 12, cy - r), (cx + i * 12, cy + r))), fill="#987442", width=2)
            p.image.paste(weave, (0, 0), ImageChops_multiply_alpha(weave, mask))
            p.oval(cx, cy, r, r * .55, None, "#dcbc83", 3.5)
            p.oval(cx, cy, r * .955, r * .505, None, "#b28a52", 1)
            p.arc(cx, cy - 23, 20, 15, math.pi, TAU, "#715836", 6)
            p.arc(cx - 1, cy - 24, 19, 14, math.pi + .1, TAU - .1, "#c8ab73", 1.3)
            return p.finish()
        return self._cached(("lid",), build)

    def _steam(self, image, game, b, h, local, pointer, result=False):
        revealed = bool(local.get("revealed"))
        if revealed:
            basket, collapse = self._basket(b, h, bool(local.get("tasted")))
            self._place(image, basket, 640, 326)
            age = float(local.get("revealTime", 3))
            if age < 2.2:
                fog = self._cached(("reveal-fog", round(age * 10)), lambda: self._fog(age))
                self._place(image, fog, 640, 326)
            if local.get("tasted"):
                plate = self._cached(("tasting-plate",), self._tasting_plate)
                self._place(image, plate, 955, 326)
                self._place(image, self._bun(55, b, h, 0, collapse, True), 955, 326)
                self._label(image, "咬开看看馅", 955, 421, 12, "#e6d9b6", "title")
            return
        elapsed = float(local.get("elapsed", 0))
        steam = float(local.get("steam", .25))
        wobble = math.sin(elapsed * 22) * 1.6 if steam > .8 else 0
        # The lid's centre is at y=110 inside a 270px sprite.
        self._place(image, self._lid(), 640 + wobble, 351)
        vapour = self._cached(("vapour", round(elapsed * 8), round(steam * 10)), lambda: self._vapour(elapsed, steam))
        self._place(image, vapour, 640, 282)
        cooked = float(local.get("cooked", 0))
        d = ImageDraw.Draw(image)
        for i in range(5):
            x = 640 + (i - 2) * 18
            d.ellipse((x - 3, 181, x + 3, 187), fill=GOLD if cooked > i / 5 else "#7e8168")
        fire = float(local.get("fire", .55))
        # Active track and endpoints correspond to the integration hitboxes.
        d.rounded_rectangle((430, 470, 850, 478), 4, fill="#213021")
        x0 = 430 + (.45 - .25) / .7 * 420
        x1 = 430 + (.65 - .25) / .7 * 420
        d.line((x0, 474, x1, 474), fill="#7c9875", width=8)
        xx = 430 + _clamp((fire - .25) / .7) * 420
        knob = self._cached(("fire-knob",), self._fire_knob)
        self._place(image, knob, xx, 474)
        self._label(image, "小火", 378, 475, 14, "#eadfc3", "title")
        self._label(image, "大火", 902, 475, 14, "#eadfc3", "title")
        line = "把手松动了，可以揭盖了" if cooked >= 1 else "汽太急了，收一点火" if steam > .8 else "汽还轻着，添一点火" if steam < .4 else "火候合适，等包子蒸熟"
        self._label(image, line, 640, 446, 13, "#e8d6ae", "title")

    @staticmethod
    def _fire_knob():
        p = _Painter((32, 42))
        p.oval(16, 22, 11, 16, "#9e793b")
        p.oval(15, 20, 10, 15, "#d1a44e", "#e2c27e", 1)
        p.line(((12, 10), (12, 27)), "#ead299", 1)
        return p.finish()

    def _tasting_plate(self):
        p = _Painter((180, 180))
        self._shadow(p, 92, 97, 76, 71, 70, 4)
        self._gradient_oval(p, 90, 90, 78, 76, "#fbf3de", "#d6d1ae")
        p.oval(90, 90, 65, 63, None, "#d0ccaa", 1)
        p.arc(90, 90, 71, 69, math.pi, math.pi * 1.8, "#fff9e6", 1.2)
        return p.finish()

    @staticmethod
    def _fog(age):
        p = _Painter((430, 380))
        alpha = round(120 * max(0, 1 - age / 2.2))
        for i in range(11):
            a = i * 2.4
            p.oval(215 + math.cos(a) * (28 + age * 50), 190 + math.sin(a) * 45 - age * 16,
                   54, 34, (241, 238, 214, alpha))
        p.image = p.image.filter(ImageFilter.GaussianBlur(7 * SCALE))
        return p.finish()

    @staticmethod
    def _vapour(elapsed, steam):
        p = _Painter((350, 260))
        for i in range(7):
            phase = (elapsed * .55 + i * .143) % 1
            x = 175 + math.sin(i * 2.4) * 101
            y = 207 - phase * 125
            alpha = round((1 - phase) * (25 + steam * 105))
            points = []
            for j in range(21):
                yy = y - j * 2.5
                xx = x + math.sin(elapsed * 1.5 + i + j * .22) * (4 + j * .22)
                points.append((xx, yy))
            p.line(points, (236, 236, 210, alpha), 1.6 + steam * 1.1)
        p.image = p.image.filter(ImageFilter.GaussianBlur(.65 * SCALE))
        return p.finish()

    def _feedback(self, game, step, local, result):
        if result:
            quality = getattr(game, "result_quality", "合格")
            lines = getattr(game, "RESULT_LINES", {})
            return lines.get(quality, "这一步已做好，接着往下试试。")
        elapsed = float(local.get("elapsed", 0))
        if getattr(game, "feedback", "") and elapsed < float(getattr(game, "feedback_until", 0)):
            return str(game.feedback)
        if step == "pleat" and int(local.get("pleats", 0)) >= 22:
            missing = (getattr(game, "metrics", {}).get("hero", {}).get("pleatClosed", [1] * 22)).count(0)
            return "还有边没合住，可以先补合，再封口。" if missing else "褶边已合住，按住中心或点击下方按钮封口。"
        if step == "steam" and local.get("revealed"):
            if local.get("tasted"):
                return "酱油放多了点，下一笼少放一点。" if game.metrics.get("batch", {}).get("soyDose", 0) > .78 else "……好像没有外公做的好吃。"
            comment = getattr(game, "_bun_comment", None)
            return comment() if callable(comment) else "蒸好了，趁热尝尝吧。"
        return self.INSTRUCTIONS[step]

    def _reading(self, image, game):
        overlay = Image.new("RGBA", SIZE, (5, 10, 7, 198))
        image.paste(overlay, (0, 0), overlay)
        p = _Painter((944, 580))
        self._shadow(p, 472, 291, 452, 268, 170, 9)
        p.rect((16, 12, 928, 568), "#efe5cf", 7, "#b6a879", .8)
        p.line(((48, 72), (896, 72)), "#b9aa84", .7)
        modal = p.finish()
        self._place(image, modal, 168, 91, False)
        self._label(image, "外公手账 · 厨房见闻", 225, 140, 25, "#354333", "title", "left")
        culture = getattr(game, "CULTURE", {})
        yy = 193
        for step in self.NAMES:
            note = str(culture.get(step, "")) if isinstance(culture, dict) else ""
            self._label(image, self.NOTE_TITLES[step], 226, yy, 16, "#745634", "title", "left")
            rows = self._wrap(note, 816, 14)
            for j, row in enumerate(rows[:2]):
                self._label(image, row, 226, yy + 25 + j * 21, 14, "#46513d", align="left")
            yy += 75
        sprite = self._cached(("close-reading",), lambda: self._button_sprite(220, 42, "合上手账", True))
        self._place(image, sprite, 530, 608, False)

    def render(self, game, result=False):
        """Return current artwork; the supplied game remains unchanged.

        Food follows ``metrics['batch']``/``metrics['hero']``.  Gesture cues use
        ``local``/``pointer_input``; helpers and result buttons are supplied by
        ``game._art_controls()``.  Returned images are independent RGB copies.
        """
        step = getattr(game, "step", "knead")
        if step not in self.NAMES:
            step = "knead"
        local = getattr(game, "local", {})
        metrics = getattr(game, "metrics", {})
        batch, hero = metrics.get("batch", {}), metrics.get("hero", {})
        pointer = getattr(game, "pointer_input", None)
        controls_fn = getattr(game, "_art_controls", None)
        controls = controls_fn() if callable(controls_fn) else []
        # The renderer does not tick or persist; copying the cached room is the
        # only full-frame work during normal play.  Text and large geometry are
        # reused while food and pointer-dependent cues stay state-driven.
        image = self._base.copy()
        self._header(image, step, bool(result))
        if step == "knead":
            self._dough(image, game, batch, local, pointer)
        elif step == "filling":
            self._filling(image, game, batch, local, pointer, bool(result))
        elif step == "wrapper":
            self._wrapper(image, game, hero, local, pointer, bool(result))
        elif step == "pleat":
            self._pleat(image, game, batch, hero, local, pointer, bool(result))
        else:
            self._steam(image, game, batch, hero, local, pointer, bool(result))
        self._label(image, self._feedback(game, step, local, bool(result)), 640, 576, 14,
                    "#eee2c4", "bold", max_width=1000)
        culture = getattr(game, "CULTURE", {})
        if local.get("cultureTime") is not None and isinstance(culture, dict):
            self._label(image, culture.get(step, ""), 640, 607, 12, "#b7bea7", "title", max_width=1000)
        self._controls(image, controls or [])
        if getattr(game, "reading_open", False):
            self._reading(image, game)
        return image


def ImageChops_multiply_alpha(image, mask):
    """Keep a clipped weave transparent outside its drawn strands."""
    from PIL import ImageChops
    return ImageChops.multiply(image.getchannel("A"), mask)
