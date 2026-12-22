#!/usr/bin/env python3
"""Paints every VehicleUke HD pixel-art texture (call from vehicleuke_build.py)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vehicleuke_art import Canvas, text, text_width

S = 64  # texture edge in px

# =====================================================================
# KART
# =====================================================================
def kart_body(c: Canvas) -> None:
    c.vgrad(0, S, "#d64b34", "#8f2318", steps=8)
    # nose ridge + panel seams
    c.rect(0, 6, S, 8, "#ef7a54")            # top highlight ridge
    c.rect(0, 22, S, 23, "#7d1e13")          # upper seam
    c.rect(0, 44, S, 45, "#7d1e13")          # lower seam
    c.rect(0, 56, S, 57, "#5f150c")          # bottom shadow seam
    c.dither(0, 30, S, 42, "#a92f1e", 0.30, seed=11)
    # roundel + number 27
    c.disc(32, 33, 15, "#f2ede1")
    c.ring(32, 33, 15, "#b3aa97", 2)
    c.disc(32, 33, 11, "#f7f3e8")
    text(c, 32 - text_width("27", 2) // 2, 33 - 5, "27", 2, "#1a1a1e")
    c.dither(0, 48, S, 62, "#6e1a10", 0.30, seed=12)

def kart_frame(c: Canvas) -> None:
    c.vgrad(0, S, "#13a099", "#0b5a56", steps=8)
    c.rect(0, 2, S, 5, "#35c2bb")       # top tube highlight
    c.rect(0, 12, S, 14, "#0d6b67")     # weld
    c.rect(0, 30, S, 33, "#17aca4")     # mid band
    c.rect(0, 46, S, 48, "#0d6b67")     # weld
    c.rect(0, 58, S, 61, "#062f2d")     # bottom shadow
    for x in (15, 31, 47):              # weld dots
        c.rect(x, 29, x + 2, 34, "#0b4f4c")

def kart_carbon(c: Canvas) -> None:
    c.fill("#15171c")
    for y in range(0, S, 8):
        for x in range(0, S, 8):
            odd = (x // 8 + y // 8) % 2
            c.rect(x + 2, y + 2, x + 6, y + 6, "#20242b" if odd else "#101216")
            c.set_px(x + 3, y + 3, "#2e333c")
    c.border(0, 0, S, S, "#08090c", 2)

def kart_chrome(c: Canvas) -> None:
    bands = ["#eef1f4", "#c3c9d0", "#878e98", "#f7fafc", "#646b75", "#b6bcc4", "#dde2e7", "#767d87"]
    for i, col in enumerate(bands):
        c.rect(0, i * 8, S, (i + 1) * 8, col)
    for x in range(0, S, 16):
        c.rect(x, 0, x + 1, S, "#565d66")
    c.dither(0, 0, S, S, "#ffffff", 0.05, seed=13)

def kart_dash(c: Canvas) -> None:
    c.fill("#0e1014")
    c.vgrad(0, 10, "#1c2026", "#101216", steps=3)
    for cx in (19, 45):
        c.disc(cx, 30, 8, "#e9dfc9")
        c.ring(cx, 30, 8, "#7a7462", 1)
        c.disc(cx, 30, 6, "#f5eeda")
        c.rect(cx - 1, 27, cx + 1, 32, "#c23b2e")   # needle
        c.set_px(cx, 30, "#1a1a1a")
    for i, col in enumerate(("#d24f3e", "#d8a23a", "#3fae5a")):
        c.disc(26 + i * 6, 50, 2, col)
    c.rect(0, 58, S, 59, "#1c2026")

def kart_glass(c: Canvas) -> None:
    c.fill("#79b4d6")
    c.vgrad(0, 24, "#8fc6e4", "#6aa7cc", steps=4)
    # diagonal light streaks
    for i in range(22):
        c.set_px(6 + i, 44 - i, "#dcf0fa"); c.set_px(7 + i, 45 - i, "#dcf0fa")
    for i in range(12):
        c.set_px(28 + i, 44 - i, "#c8e4f2")
    c.dither(0, 40, S, 63, "#4f87a6", 0.25, seed=14)
    c.border(0, 0, S, S, "#35617c", 2)

def kart_grille(c: Canvas) -> None:
    c.fill("#14161a")
    for x in range(4, S, 8):
        c.rect(x, 6, x + 3, S - 6, "#3c414b")
        c.rect(x, 6, x + 1, S - 6, "#565d68")
    c.disc(32, 32, 6, "#101216")
    c.ring(32, 32, 6, "#8f1f16", 2)
    c.ring(32, 32, 3, "#b8442f", 1)

def kart_headlight(c: Canvas) -> None:
    c.fill("#cfc9b2")
    c.disc(32, 32, 26, "#f7f2da")
    c.disc(32, 32, 18, "#fffce9")
    c.disc(32, 32, 9, "#ffffff")
    c.ring(32, 32, 26, "#8f8a74", 2)
    c.set_px(24, 24, "#ffffff"); c.set_px(25, 23, "#ffffff"); c.set_px(23, 25, "#ffffff")
    c.dither(0, 52, S, 63, "#a39e87", 0.3, seed=15)

def kart_taillight(c: Canvas) -> None:
    c.fill("#7a1414")
    c.vgrad(0, S, "#c22525", "#5f0d0d", steps=6)
    c.rect(0, 20, S, 23, "#e05545")
    c.rect(0, 38, S, 41, "#e05545")
    c.set_px(18, 14, "#ffb3a3"); c.set_px(19, 13, "#ffb3a3"); c.set_px(20, 12, "#ffb3a3")
    c.border(0, 0, S, S, "#420808", 2)

def kart_amber(c: Canvas) -> None:
    c.fill("#a8761f")
    c.vgrad(0, S, "#d8a23a", "#7d5311", steps=6)
    for y in (16, 30, 44):
        c.rect(0, y, S, y + 3, "#f2c96a")
        c.rect(0, y + 3, S, y + 4, "#6e4d12")

def kart_seat(c: Canvas) -> None:
    c.fill("#141519")
    c.rect(6, 0, S - 6, S, "#1b1c21")
    c.rect(10, 0, S - 10, S, "#22232a")
    # center channel + stitching
    c.rect(26, 0, 38, S, "#17181d")
    for y in range(4, S, 8):
        c.rect(28, y, 30, y + 4, "#3a3c45")
        c.rect(34, y, 36, y + 4, "#3a3c45")
    c.border(0, 0, S, S, "#0a0b0e", 2)

def kart_spring(c: Canvas) -> None:
    c.fill("#b9bfc7")
    for y in range(0, S, 16):
        c.rect(0, y, S, y + 5, "#7d858e")
        c.rect(0, y + 5, S, y + 7, "#565d66")
    c.dither(0, 0, S, S, "#ffffff", 0.08, seed=16)

def kart_tire(c: Canvas) -> None:
    c.fill("#131417")
    for row, y in enumerate(range(0, S, 12)):
        off = 6 if row % 2 else 0
        for x in range(-6, S, 12):
            c.rect(x + off, y + 2, x + off + 8, y + 8, "#1f2126")
    c.dither(0, 0, S, S, "#0a0b0d", 0.25, seed=17)

# =====================================================================
# LOGAN POLIȚIE (Romanian police livery)
# =====================================================================
def police_side(c: Canvas) -> None:
    # upper white body
    c.vgrad(0, 26, "#f5f3ee", "#dcd9d1", steps=4)
    # navy band + yellow pinstripe + lower white
    c.rect(0, 26, S, 45, "#16335e")
    c.rect(0, 45, S, 49, "#e8c832")
    c.rect(0, 49, S, S, "#e8e5de")
    c.dither(0, 50, S, 62, "#c9c6bf", 0.3, seed=21)
    # РОLІТІА-style wordmark, white on navy
    s = "POLITIA"
    text(c, (S - text_width(s, 2)) // 2, 32, s, 2, "#f5f3ee")
    # panel seams
    c.rect(0, 24, S, 26, "#9d9a92")
    c.rect(0, 47, S, 48, "#8f7607")

def police_hood(c: Canvas) -> None:
    c.vgrad(0, S, "#f5f3ee", "#d3d0c9", steps=8)
    # twin angled navy slashes + yellow pinstripe toward center
    for i in range(14):
        c.set_px(10 + i, 18 + i // 2, "#16335e")
        c.set_px(10 + i, 19 + i // 2, "#16335e")
        c.set_px(53 - i, 18 + i // 2, "#16335e")
        c.set_px(53 - i, 19 + i // 2, "#16335e")
    for i in range(12):
        c.set_px(13 + i, 24 + i // 2, "#e8c832")
        c.set_px(51 - i, 24 + i // 2, "#e8c832")
    c.rect(0, 52, S, 53, "#9d9a92")
    c.dither(0, 30, S, 50, "#c6c3bb", 0.18, seed=22)

def police_body(c: Canvas) -> None:
    # warm-white sedan body, soft panel shading (no livery: sides carry it)
    c.vgrad(0, S, "#f7f5f1", "#d8d5cd", steps=8)
    c.rect(0, 6, S, 8, "#ffffff")            # top highlight ridge
    c.rect(0, 21, S, 22, "#a8a59d")          # upper seam
    c.rect(0, 42, S, 43, "#a8a59d")          # lower seam
    c.rect(0, 58, S, 59, "#76736c")          # bottom shadow
    c.dither(0, 24, S, 40, "#e4e1da", 0.35, seed=41)
    c.dither(0, 46, S, 56, "#c9c6bf", 0.3, seed=42)

def police_frame(c: Canvas) -> None:
    c.vgrad(0, S, "#33363c", "#191b1f", steps=6)
    c.rect(0, 10, S, 12, "#4a4e55")
    c.rect(0, 34, S, 35, "#4a4e55")
    for x, y in ((10, 22), (54, 22), (10, 46), (54, 46)):
        c.disc(x, y, 1, "#565b63")
    c.rect(0, 57, S, 59, "#0b0c0e")

def plate_ro(c: Canvas) -> None:
    c.fill("#f5f5f2")
    c.rect(0, 0, 13, S, "#003399")          # EU band
    text(c, 2, 26, "RO", 1, "#e8c832")
    text(c, 15, 24, "B12VU", 1, "#141414")
    c.border(0, 0, S, S, "#20242a", 2)

def siren_red(c: Canvas) -> None:
    c.vgrad(0, S, "#d43a2a", "#611210", steps=8)
    for x in range(0, S, 6):
        c.rect(x, 0, x + 2, S, "#f26a54")
    c.rect(0, 8, S, 12, "#ff8a6e")
    c.set_px(10, 8, "#ffc4b3"); c.set_px(11, 8, "#ffc4b3")
    c.border(0, 0, S, S, "#3a0808", 2)

def siren_blue(c: Canvas) -> None:
    c.vgrad(0, S, "#2a5fd4", "#0e2b66", steps=8)
    for x in range(0, S, 6):
        c.rect(x, 0, x + 2, S, "#6a9af2")
    c.rect(0, 8, S, 12, "#8ab4ff")
    c.set_px(10, 8, "#cfe2ff"); c.set_px(11, 8, "#cfe2ff")
    c.border(0, 0, S, S, "#071633", 2)

# =====================================================================
# UTB 650 (brick-red tractor, cream wheels)
# =====================================================================
def utb_red(c: Canvas) -> None:
    c.vgrad(0, S, "#b8442b", "#6e2318", steps=8)
    c.rect(0, 5, S, 7, "#d86244")
    c.rect(0, 20, S, 21, "#571a10")
    c.rect(0, 40, S, 41, "#571a10")
    c.rect(0, 57, S, 58, "#431207")
    c.dither(0, 26, S, 38, "#8f2f1e", 0.3, seed=31)
    for x, y in ((8, 10), (56, 10), (8, 48), (56, 48)):
        c.disc(x, y, 1, "#e6dcc0")

def utb_cream(c: Canvas) -> None:
    c.vgrad(0, S, "#f6efdc", "#b3a888", steps=8)
    c.rect(0, 8, S, 10, "#fffaf0")
    c.rect(0, 32, S, 33, "#8f8670")
    c.rect(0, 56, S, 57, "#6e6650")
    c.dither(0, 14, S, 50, "#d8cfae", 0.2, seed=32)

def utb_roof(c: Canvas) -> None:
    c.vgrad(0, S, "#8f2d1f", "#4e150c", steps=6)
    c.rect(0, 4, S, 6, "#b8442b")
    c.border(0, 0, S, S, "#2f0b05", 2)

def utb_black(c: Canvas) -> None:
    c.fill("#17181c")
    c.dither(0, 0, S, S, "#232529", 0.35, seed=33)
    c.dither(0, 0, S, S, "#0b0c0e", 0.3, seed=34)

def utb_frame(c: Canvas) -> None:
    c.fill("#33363c")
    c.vgrad(0, S, "#40444b", "#22252a", steps=6)
    for x, y in ((10, 12), (54, 12), (10, 52), (54, 52)):
        c.disc(x, y, 1, "#565b63")
    c.rect(0, 30, S, 32, "#4a4e55")

def utb_metal(c: Canvas) -> None:
    c.vgrad(0, S, "#83878f", "#4c5057", steps=8)
    c.rect(0, 10, S, 12, "#a8adb5")
    c.rect(0, 34, S, 35, "#36393f")
    c.dither(0, 0, S, S, "#c9ced4", 0.07, seed=35)

def utb_silver(c: Canvas) -> None:
    bands = ["#eef1f4", "#b7bdc5", "#878d95", "#dfe3e8", "#5f656d", "#c4c9cf"]
    for i, col in enumerate(bands):
        c.rect(0, i * 11, S, min((i + 1) * 11, S), col)
    c.dither(0, 0, S, S, "#ffffff", 0.05, seed=36)

def utb_lamp(c: Canvas) -> None:
    c.fill("#b9b294")
    c.disc(32, 32, 25, "#f5edcf")
    c.disc(32, 32, 15, "#fffdf0")
    c.disc(28, 28, 4, "#ffffff")
    c.ring(32, 32, 25, "#6e6852", 2)

def utb_tail(c: Canvas) -> None:
    c.fill("#4a0e0e")
    c.vgrad(0, S, "#7e1e1e", "#330808", steps=6)
    c.disc(20, 30, 6, "#a83232")
    c.disc(44, 30, 6, "#a83232")
    c.disc(20, 30, 2, "#d86a5a"); c.disc(44, 30, 2, "#d86a5a")

def utb_seat(c: Canvas) -> None:
    kart_seat(c)

def utb_logo(c: Canvas) -> None:
    c.fill("#e6dcc0")
    c.vgrad(0, S, "#f6efdc", "#b3a888", steps=6)
    s = "UTB"
    text(c, (S - text_width(s, 6)) // 2, 20, s, 6, "#a83a26")
    text(c, (S - text_width(s, 6)) // 2, 52, " ", 1, "#a83a26")
    c.rect(14, 47, 50, 49, "#a83a26")

def utb_amber(c: Canvas) -> None:
    kart_amber(c)

def utb_gauges(c: Canvas) -> None:
    c.fill("#0d0e12")
    c.vgrad(0, 8, "#1a1c22", "#0d0e12", steps=2)
    for cx in (19, 45):
        c.disc(cx, 28, 9, "#0a0b0e")
        c.ring(cx, 28, 9, "#e9dfc9", 2)
        c.ring(cx, 28, 6, "#5f6152", 1)
        c.set_px(cx, 25, "#e9dfc9")  # 12 o'clock tick
        c.rect(cx - 1, 22, cx + 1, 29, "#d8442e")
    c.disc(32, 48, 2, "#d8a23a")

def utb_plate_blue(c: Canvas) -> None:
    c.fill("#0b3fa8")
    c.vgrad(0, S, "#1a51bd", "#072b66", steps=4)
    for k in range(12):  # ring of stars
        import math
        ang = k * math.tau / 12
        c.rect(int(32 + 14 * math.cos(ang)) - 1, int(24 + 14 * math.sin(ang)) - 1,
               int(32 + 14 * math.cos(ang)) + 1, int(24 + 14 * math.sin(ang)) + 1, "#e8c832")
    text(c, 32 - text_width("RO", 3) // 2, 40, "RO", 3, "#f5f5f2")

def utb_plate_tractor(c: Canvas) -> None:
    c.fill("#f5f5f2")
    c.rect(0, 0, 13, S, "#003399")
    text(c, 2, 26, "RO", 1, "#e8c832")
    text(c, 16, 24, "UTB", 2, "#141414")
    c.border(0, 0, S, S, "#20242a", 2)

# =====================================================================
# texture registry: name -> painter
# =====================================================================
BLOCK_PAINTERS = {
    "kart_body": kart_body, "kart_frame": kart_frame, "kart_carbon": kart_carbon,
    "kart_chrome": kart_chrome, "kart_dash": kart_dash, "kart_glass": kart_glass,
    "kart_grille": kart_grille, "kart_headlight": kart_headlight, "kart_taillight": kart_taillight,
    "kart_amber": kart_amber, "kart_seat": kart_seat, "kart_spring": kart_spring, "kart_tire": kart_tire,
    "police_side": police_side, "police_hood": police_hood, "police_body": police_body,
    "police_frame": police_frame, "plate_ro": plate_ro,
    "siren_red": siren_red, "siren_blue": siren_blue,
    "utb_red": utb_red, "utb_cream": utb_cream, "utb_roof": utb_roof, "utb_black": utb_black,
    "utb_frame": utb_frame, "utb_metal": utb_metal, "utb_silver": utb_silver, "utb_lamp": utb_lamp,
    "utb_tail": utb_tail, "utb_seat": utb_seat, "utb_logo": utb_logo, "utb_amber": utb_amber,
    "utb_gauges": utb_gauges, "utb_plate_blue": utb_plate_blue, "utb_plate_tractor": utb_plate_tractor,
}

def paint_block_textures(out_dir: Path) -> int:
    n = 0
    for name, painter in sorted(BLOCK_PAINTERS.items()):
        c = Canvas(S, S, rgba=False, bg="#000000")
        painter(c)
        c.save(out_dir / f"{name}.png")
        n += 1
    return n

# =====================================================================
# item icons (transparent, side view, facing right)
# =====================================================================
def _wheel(c: Canvas, cx: float, cy: float, r: float, rim: str, rim2: str) -> None:
    c.disc(cx, cy, r, "#141518")
    c.disc(cx, cy, r - 1.5, "#1d1e22")
    c.disc(cx, cy, r * 0.55, rim)
    c.disc(cx, cy, r * 0.30, rim2)
    c.disc(cx, cy, 1.2, "#0d0d10")

def icon_go_kart(c: Canvas) -> None:
    # frame rails (teal)
    c.rect(10, 41, 54, 44, "#13a099")
    c.rect(10, 41, 54, 42, "#35c2bb")
    # red side pod
    c.rect(14, 32, 40, 42, "#d64b34")
    c.rect(14, 32, 40, 34, "#ef7a54")
    c.rect(14, 40, 40, 42, "#8f2318")
    # roundel with 27
    c.disc(28, 36, 5, "#f2ede1")
    text(c, 28 - text_width("27", 1) // 2, 34, "27", 1, "#1a1a1e")
    # nose cone to the right
    c.rect(40, 35, 56, 41, "#c23b2e")
    c.rect(40, 35, 56, 36, "#e05a3e")
    c.rect(52, 37, 56, 39, "#8f1f16")
    # seat scoop
    c.rect(19, 22, 33, 33, "#141519")
    c.rect(19, 22, 33, 24, "#22232a")
    c.rect(24, 16, 30, 23, "#141519")   # headrest
    c.rect(24, 16, 30, 17, "#2a2b33")
    # steering column + hoop
    c.rect(33, 22, 36, 33, "#33363c")
    c.ring(33, 18, 4.5, "#141519", 1.6)
    c.ring(33, 18, 4.5, "#33363c", 0.8)
    # exhaust (chrome) at the back
    c.rect(9, 28, 13, 32, "#c3c9d0")
    c.rect(9, 28, 13, 29, "#f2f4f6")
    # wheels
    _wheel(c, 15, 47, 9, "#2f3238", "#4a4e55")
    _wheel(c, 49, 47, 9, "#2f3238", "#4a4e55")
    # headlight dot
    c.disc(55, 38, 1.3, "#fff8d9")

def icon_logan_politie(c: Canvas) -> None:
    # cabin + body silhouette (warm white)
    c.rect(15, 20, 47, 36, "#f5f3ee")
    c.rect(15, 20, 47, 21, "#ffffff")
    c.rect(6, 33, 58, 46, "#f5f3ee")
    c.disc(6, 40, 6, "#f5f3ee"); c.disc(58, 40, 6, "#f5f3ee")
    # lower skirt + shadow
    c.rect(6, 44, 58, 46, "#c9c6bf")
    # windows (navy) with B-pillar
    c.rect(18, 23, 30, 33, "#16335e")
    c.rect(33, 23, 44, 33, "#16335e")
    c.rect(21, 24, 23, 27, "#3d5a86")   # glass glints
    c.rect(36, 24, 38, 27, "#3d5a86")
    # poliția livery: navy band + yellow pinstripe
    c.rect(6, 38, 58, 43, "#16335e")
    c.rect(6, 43, 58, 44, "#e8c832")
    s = "POLITIA"
    text(c, 32 - text_width(s, 1) // 2, 39, s, 1, "#f5f3ee")
    # light bar (red/blue)
    c.rect(24, 17, 32, 21, "#d43a2a")
    c.rect(24, 17, 32, 18, "#f26a54")
    c.rect(32, 17, 40, 21, "#2a5fd4")
    c.rect(32, 17, 40, 18, "#8ab4ff")
    # headlights / tail
    c.rect(56, 37, 59, 39, "#fff8d9")
    c.rect(5, 37, 8, 39, "#c22525")
    # plate
    c.rect(54, 44, 59, 46, "#f5f5f2")
    # wheels
    _wheel(c, 16, 46, 6.5, "#3a3d42", "#565b63")
    _wheel(c, 48, 46, 6.5, "#3a3d42", "#565b63")

def icon_utb_650(c: Canvas) -> None:
    # exhaust stack (silver) with rain cap
    c.rect(30, 10, 35, 33, "#c3c9d0")
    c.rect(30, 10, 32, 33, "#eef1f4")
    c.rect(29, 7, 36, 11, "#878d95")
    # cabin: cream roof + posts (open cab)
    c.rect(16, 2, 44, 7, "#e6dcc0")
    c.rect(16, 2, 44, 3, "#fffaf0")
    c.rect(16, 7, 18, 32, "#b3a888")
    c.rect(42, 7, 44, 32, "#b3a888")
    # seat
    c.rect(21, 22, 30, 33, "#141519")
    c.rect(21, 22, 30, 24, "#2a2b33")
    # hood (brick red), stepping down toward the nose
    c.rect(26, 30, 52, 45, "#b8442b")
    c.rect(26, 30, 52, 32, "#d86244")
    c.rect(46, 33, 58, 45, "#a83a26")
    # grille + headlamp
    c.rect(54, 33, 58, 45, "#14161a")
    for y in range(35, 44, 3):
        c.rect(55, y, 58, y + 1, "#3c414b")
    c.disc(50, 36, 2.5, "#fff8d9")
    # cream logo sliver on the hood
    c.rect(28, 37, 40, 40, "#e6dcc0")
    text(c, 29, 37, "UTB", 1, "#a83a26")
    # chassis bar
    c.rect(20, 43, 52, 46, "#33363c")
    # wheels: big rear, small front
    _wheel(c, 17, 45, 13, "#e6dcc0", "#b3a888")
    _wheel(c, 49, 48, 9, "#e6dcc0", "#b3a888")

ICON_PAINTERS = {
    "go_kart": icon_go_kart,
    "logan_politie": icon_logan_politie,
    "utb_650": icon_utb_650,
}

def paint_item_icons(out_dir: Path) -> int:
    n = 0
    for name, painter in sorted(ICON_PAINTERS.items()):
        c = Canvas(S, S, rgba=True)  # transparent background
        painter(c)
        c.save(out_dir / f"{name}.png")
        n += 1
    return n

# =====================================================================
# mod icon (512x512)
# =====================================================================
def _rr(c: Canvas, x0: int, y0: int, x1: int, y1: int, r: int, color: str, alpha: int = 255) -> None:
    c.rect(x0 + r, y0, x1 - r, y1, color, alpha)
    c.rect(x0, y0 + r, x1, y1 - r, color, alpha)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        c.disc(cx, cy, r, color, alpha)

def paint_mod_icon(path: Path) -> None:
    W = 512
    c = Canvas(W, W, rgba=False, bg="#0b101f")
    _rr(c, 0, 0, W, W, 96, "#101a30")
    _rr(c, 18, 18, W - 18, W - 18, 84, "#13a099")
    _rr(c, 30, 30, W - 30, W - 30, 74, "#101a30")
    # big VU wordmark (top)
    text(c, 86, 66, "V", 44, "#f5f3ee")
    text(c, 86 + text_width("V", 44) + 44, 66, "U", 44, "#d64b34")
    # mini go-kart (center)
    kx, ky = 96, 292
    c.rect(kx, ky + 62, kx + 320, ky + 76, "#13a099")          # frame
    c.rect(kx + 55, ky + 28, kx + 180, ky + 64, "#d64b34")     # pod
    c.rect(kx + 55, ky + 28, kx + 180, ky + 38, "#ef7a54")
    c.disc(kx + 132, ky + 44, 17, "#f2ede1")                   # roundel
    text(c, kx + 132 - text_width("27", 3) // 2, ky + 37, "27", 3, "#1a1a1e")
    c.rect(kx + 100, ky, kx + 155, ky + 32, "#141519")         # seat
    c.rect(kx + 180, ky + 38, kx + 315, ky + 62, "#c23b2e")    # nose
    _wheel(c, kx + 60, ky + 92, 32, "#2f3238", "#4a4e55")
    _wheel(c, kx + 265, ky + 92, 32, "#2f3238", "#4a4e55")
    c.save(path)

def icon_remorca_mica(c: Canvas) -> None:
    # small single-axle utility trailer, side view, facing right
    # drawbar triangle
    for i in range(14):
        c.set_px(8 + i, 40 - i // 3, "#33363c")
        c.set_px(8 + i, 41 - i // 3, "#4a4e55")
    # flatbed
    c.rect(18, 26, 58, 34, "#6b4a2a")
    c.rect(18, 26, 58, 28, "#8a6136")
    c.rect(18, 32, 58, 34, "#3f2a17")
    # side rails (stakes)
    for x in range(20, 57, 7):
        c.rect(x, 20, x + 2, 26, "#4a4e55")
    # mudguard
    c.rect(38, 32, 52, 35, "#33363c")
    # single wheel
    _wheel(c, 45, 42, 9, "#4a4e55", "#6d7178")
    # rear tail light + plate
    c.set_px(57, 30, "#c22525")
    c.rect(54, 33, 58, 35, "#f5f5f2")

def icon_remorca_rm5t(c: Canvas) -> None:
    # big tandem RM-5T trailer with side boards, facing right
    # drawbar
    for i in range(16):
        c.set_px(2 + i, 44 - i // 4, "#33363c")
        c.set_px(2 + i, 45 - i // 4, "#4a4e55")
    # ochre-red weathered bed
    c.rect(14, 24, 58, 32, "#a8452a")
    c.rect(14, 24, 58, 26, "#c86240")
    c.rect(14, 30, 58, 32, "#5f2318")
    # side boards (stakes)
    for x in range(15, 57, 5):
        c.rect(x, 16, x + 3, 24, "#8f2f1e")
        c.set_px(x + 1, 16, "#d86244")
    # top rail
    c.rect(14, 15, 58, 16, "#6e2318")
    # tandem axle wheels
    _wheel(c, 30, 40, 8, "#4a4e55", "#6d7178")
    _wheel(c, 46, 40, 8, "#4a4e55", "#6d7178")
    # tail lights + plate
    c.rect(57, 28, 60, 30, "#c22525")
    c.rect(53, 33, 58, 35, "#f5f5f2")

ICON_PAINTERS.update({
    "remorca_mica": icon_remorca_mica,
    "remorca_rm5t": icon_remorca_rm5t,
})
