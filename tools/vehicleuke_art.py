#!/usr/bin/env python3
"""Procedural HD pixel-art for VehicleUke (64x64 textures, side-view item icons, mod icon).

Everything is drawn in code (no external images): deterministic, resolution-independent
palettes, chunky HD-pixel shading. Pure stdlib; writes PNG directly.
"""
from __future__ import annotations

import struct
import zlib
from pathlib import Path

# ---------- minimal PNG writer ------------------------------------------------
def write_png(path: Path, w: int, h: int, rgb: bytes, rgba: bool) -> None:
    channels = 4 if rgba else 3
    stride = w * channels
    raw = bytearray()
    for y in range(h):
        raw.append(0)  # filter type 0
        raw += rgb[y * stride:(y + 1) * stride]
    color_type = 6 if rgba else 2
    def chunk(tag: bytes, payload: bytes) -> bytes:
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", zlib.crc32(tag + payload))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, color_type, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)

# ---------- canvas -----------------------------------------------------------
def _hx(c: str):
    c = c.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))

class Canvas:
    def __init__(self, w: int, h: int, rgba: bool = True, bg=None):
        self.w, self.h, self.rgba = w, h, rgba
        ch = 4 if rgba else 3
        self.px = bytearray(w * h * ch)
        if bg:
            self.fill(bg)

    def _off(self, x: int, y: int) -> int:
        return (y * self.w + x) * (4 if self.rgba else 3)

    def set_px(self, x: int, y: int, color: str, alpha: int = 255) -> None:
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        r, g, b = _hx(color)
        o = self._off(x, y)
        self.px[o:o + 3] = bytes((r, g, b))
        if self.rgba:
            self.px[o + 3] = alpha

    def get_px(self, x: int, y: int):
        o = self._off(x, y)
        return tuple(self.px[o:o + (4 if self.rgba else 3)])

    def fill(self, color: str) -> None:
        r, g, b = _hx(color)
        ch = 4 if self.rgba else 3
        for i in range(0, len(self.px), ch):
            self.px[i:i + 3] = bytes((r, g, b))
            if self.rgba:
                self.px[i + 3] = 255

    def rect(self, x0, y0, x1, y1, color: str, alpha: int = 255) -> None:
        """inclusive-exclusive rect"""
        for y in range(y0, y1):
            for x in range(x0, x1):
                self.set_px(x, y, color, alpha)

    def border(self, x0, y0, x1, y1, color: str, width: int = 1, alpha: int = 255) -> None:
        for t in range(width):
            for x in range(x0 + t, x1 - t):
                self.set_px(x, y0 + t, color, alpha); self.set_px(x, y1 - 1 - t, color, alpha)
            for y in range(y0 + t, y1 - t):
                self.set_px(x0 + t, y, color, alpha); self.set_px(x1 - 1 - t, y, color, alpha)

    def disc(self, cx: float, cy: float, r: float, color: str, alpha: int = 255) -> None:
        r2 = r * r
        for y in range(int(cy - r - 1), int(cy + r + 1) + 1):
            for x in range(int(cx - r - 1), int(cx + r + 1) + 1):
                dx, dy = x + 0.5 - cx, y + 0.5 - cy
                if dx * dx + dy * dy <= r2:
                    self.set_px(x, y, color, alpha)

    def ring(self, cx: float, cy: float, r: float, color: str, width: float = 1.0, alpha: int = 255) -> None:
        for y in range(int(cy - r - 1), int(cy + r + 1) + 1):
            for x in range(int(cx - r - 1), int(cx + r + 1) + 1):
                d = ((x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2) ** 0.5
                if abs(d - r) <= width / 2:
                    self.set_px(x, y, color, alpha)

    def vgrad(self, y0: int, y1: int, top: str, bottom: str, steps: int = 6) -> None:
        """banded vertical gradient (pixel-art style)"""
        tr, tg, tb = _hx(top); br, bg_, bb = _hx(bottom)
        for band in range(steps):
            t = band / (steps - 1)
            col = (int(tr + (br - tr) * t), int(tg + (bg_ - tg) * t), int(tb + (bb - tb) * t))
            yb0 = y0 + (y1 - y0) * band // steps
            yb1 = y0 + (y1 - y0) * (band + 1) // steps
            for y in range(yb0, yb1):
                for x in range(self.w):
                    self.set_px(x, y, "#%02x%02x%02x" % col)

    def dither(self, x0, y0, x1, y1, color: str, density: float = 0.35, seed: int = 7, alpha: int = 255) -> None:
        """deterministic 1-pixel dither sprinkled over the region"""
        for y in range(y0, y1):
            for x in range(x0, x1):
                hsh = zlib.crc32(f"{seed}:{x}:{y}".encode()) % 1000
                if hsh < density * 1000:
                    self.set_px(x, y, color, alpha)

    def save(self, path: Path) -> None:
        write_png(path, self.w, self.h, bytes(self.px), self.rgba)

# ---------- 3x5 pixel font ----------------------------------------------------
FONT = {
    "0": ["111", "101", "101", "101", "111"],
    "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"],
    "3": ["111", "001", "111", "001", "111"],
    "4": ["101", "101", "111", "001", "001"],
    "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"],
    "7": ["111", "001", "010", "010", "010"],
    "8": ["111", "101", "111", "101", "111"],
    "9": ["111", "101", "111", "001", "111"],
    "A": ["010", "101", "111", "101", "101"],
    "B": ["110", "101", "110", "101", "110"],
    "C": ["111", "100", "100", "100", "111"],
    "E": ["111", "100", "110", "100", "111"],
    "H": ["101", "101", "111", "101", "101"],
    "K": ["101", "110", "100", "110", "101"],
    "I": ["111", "010", "010", "010", "111"],
    "L": ["100", "100", "100", "100", "111"],
    "N": ["101", "111", "101", "101", "101"],
    "O": ["111", "101", "101", "101", "111"],
    "P": ["111", "101", "111", "100", "100"],
    "R": ["110", "101", "110", "101", "101"],
    "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"],
    "V": ["101", "101", "101", "101", "010"],
    "-": ["000", "000", "111", "000", "000"],
    " ": ["000", "000", "000", "000", "000"],
}

def text(c: Canvas, x: int, y: int, s: str, scale: int, color: str, alpha: int = 255) -> int:
    """draw 3x5 text; returns x advance end"""
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch)
        if glyph is None:
            cx += (3 + 1) * scale
            continue
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    c.rect(cx + gx * scale, y + gy * scale, cx + (gx + 1) * scale, y + (gy + 1) * scale, color, alpha)
        cx += (3 + 1) * scale
    return cx

def text_width(s: str, scale: int) -> int:
    return len(s) * 4 * scale - scale
