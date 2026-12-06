"""Tiny risograph engine: draw ink density maps, then halftone + grain + misregister them."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PAPER = '#f6efe6'
INKS = {'pink': '#ff4fa3', 'orange': '#ff7b2c', 'navy': '#2b2458'}
ANGLE = {'pink': 15, 'orange': 75, 'navy': 45}
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, 'fonts')
BUILD = os.path.join(HERE, 'build')          # temporary PNG layers
ASSETS = os.path.join(HERE, '..', 'assets')  # where the final SVGs go
os.makedirs(BUILD, exist_ok=True)
def font(name, size):
    p = {'black': 'archivo-black-latin-400-normal.woff',
         'mono': 'space-mono-latin-400-normal.woff',
         'monob': 'space-mono-latin-700-normal.woff'}[name]
    return ImageFont.truetype(os.path.join(FONTS, p), size)

class Plate:
    """One ink: a density map in [0,1], drawn with PIL in 'L' mode and combined with max."""
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.d = np.zeros((h, w), np.float32)
    def _stamp(self, fn, density):
        im = Image.new('L', (self.w, self.h), 0)
        fn(ImageDraw.Draw(im))
        m = np.asarray(im, np.float32) / 255.0
        self.d = np.maximum(self.d, m * density)
        return m
    def poly(self, pts, density=1.0): return self._stamp(lambda d: d.polygon(pts, fill=255), density)
    def ellipse(self, box, density=1.0): return self._stamp(lambda d: d.ellipse(box, fill=255), density)
    def rect(self, box, density=1.0): return self._stamp(lambda d: d.rectangle(box, fill=255), density)
    def line(self, pts, width, density=1.0): return self._stamp(lambda d: d.line(pts, fill=255, width=width, joint='curve'), density)
    def outline_ellipse(self, box, width, density=1.0): return self._stamp(lambda d: d.ellipse(box, outline=255, width=width), density)
    def outline_poly(self, pts, width, density=1.0):
        return self._stamp(lambda d: d.line(list(pts) + [pts[0]], fill=255, width=width, joint='curve'), density)
    def text(self, xy, s, fnt, density=1.0, anchor='la'):
        return self._stamp(lambda d: d.text(xy, s, font=fnt, fill=255, anchor=anchor), density)
    def mask(self, m, density):
        self.d = np.maximum(self.d, m * density)
    def erase(self, m):
        self.d = self.d * (1 - m)

def radial(w, h, cx, cy, r, d0, d1):
    yy, xx = np.mgrid[0:h, 0:w]
    t = np.clip(np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r, 0, 1)
    return (d0 + (d1 - d0) * t).astype(np.float32)

def linear(w, h, y0, y1, d0, d1):
    yy = np.mgrid[0:h, 0:w][0]
    t = np.clip((yy - y0) / max(1, (y1 - y0)), 0, 1)
    return (d0 + (d1 - d0) * t).astype(np.float32)

def halftone(D, angle, cell=7, seed=0):
    """Amplitude-modulated round dots; solid where D ~ 1."""
    h, w = D.shape
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(angle)
    u = xx * math.cos(a) + yy * math.sin(a)
    v = -xx * math.sin(a) + yy * math.cos(a)
    fu = (u / cell) % 1 - .5
    fv = (v / cell) % 1 - .5
    dist = np.sqrt(fu ** 2 + fv ** 2)          # 0 .. .707
    r = np.sqrt(np.clip(D, 0, 1) / math.pi)    # dot radius in cell units for that coverage
    ink = (dist < r) | (D > .93)
    ink &= D > .03
    # ink texture: blotchy coverage + speckle holes
    blot = Image.fromarray((rng.random((h // 6 + 1, w // 6 + 1)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    blot = np.asarray(blot.filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
    holes = (blot < .22) & (rng.random((h, w)) < .5)
    ink &= ~holes
    return ink

def to_png(ink_mask, color, path, offset=(0, 0)):
    h, w = ink_mask.shape
    m = np.roll(np.roll(ink_mask, offset[1], 0), offset[0], 1)
    c = tuple(int(color.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
    im = Image.fromarray(m.astype(np.uint8), 'P')
    im.putpalette([0, 0, 0] + list(c))
    im.save(path, transparency=0, optimize=True, bits=1)
    return im

def paper_grain(w, h, path, seed=1):
    rng = np.random.default_rng(seed)
    rgba = np.zeros((h, w, 4), np.uint8)
    rgba[..., :3] = (120, 100, 90)
    r = rng.random((h, w))
    a = np.where(r < .035, (40 + r / .035 * 80), 0).astype(np.uint8)
    rgba[..., 3] = a
    Image.fromarray(rgba).save(path, optimize=True)
