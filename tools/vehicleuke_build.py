#!/usr/bin/env python3
"""Builds the VehicleUke content mod end to end (v0.2.0 "Flota completa").

  tools/vehicleuke_art.py    -> procedural HD pixel-art primitives (PNG writer, 3x5 font)
  tools/vehicleuke_paint.py  -> every texture/icon painted in code (no images copied blindly)
  tools/vehicleuke_fleet.py  -> fleet: our geometry re-namespaced, merged where needed,
                                16x16 legacy textures/icons, items/recipes/langs emitted
  this script                -> assembles mods/vehicleuke/content/, packages
                                mods/vehicleuke/dist/vehicleuke.hmod (deterministic)

Scope rule: only this repo's ORIGINAL work is reused (go_kart_body & the Go-Kart
cube models, the UTB 650 and tractor trailers, the 261-element police Logan).
OBJ/NeoForge-loader models (supercar, brigadeiro) are intentionally NOT shipped.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import vehicleuke_paint as vp      # noqa: E402
import vehicleuke_fleet as fleet   # noqa: E402

MOD_DIR = ROOT / "mods" / "vehicleuke"
CONTENT = MOD_DIR / "content"
DIST = MOD_DIR / "dist"
TEXTURE_SCALE = 4  # hero models: 16 -> 64

# Hero models (our geometry, HD 64x64 textures, UVs x4)
HERO_SOURCES = {
    "go_kart_body": ROOT / "content/assets/gokart/models/block/go_kart_body.json",
    "utb_650_body": ROOT / "vehicle-plugin-horizon/next-vehicle/utb/assets/utb_650_body.json",
}

NS_REMAP = [("gokart:block/", "vehicleuke:block/"), ("gokart:item/", "vehicleuke:block/"),
            ("vehicle:item/", "vehicleuke:block/"), ("vehicle:block/", "vehicleuke:block/")]

def remap_hero(src: Path, texture_scale: int) -> dict:
    doc = json.loads(src.read_text(encoding="utf-8"))
    textures = {}
    for key, ref in doc.get("textures", {}).items():
        for old, new in NS_REMAP:
            if ref.startswith(old):
                ref = new + ref[len(old):]
                break
        textures[key] = ref
    doc["textures"] = textures
    for element in doc.get("elements", []):
        for face in element.get("faces", {}).values():
            uv = face.get("uv")
            if isinstance(uv, list) and len(uv) == 4:
                face["uv"] = [v * texture_scale for v in uv]
    return doc

def write_json(path: Path, doc) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

def emit_manifest() -> None:
    (CONTENT / "horizon-mod.toml").write_text(
        'id = "vehicleuke"\n'
        'name = "VehicleUke"\n'
        'version = "0.2.0"\n'
        'description = "HD original vehicles for Horizon: Go-Kart, Dacia Logan Politia, UTB 650, off-roaders, ambulances, fire engine, trailers. Own models, EN/RO."\n'
        'authors = ["ExMarius"]\n'
        'license = "MIT AND CC-BY-4.0"\n'
        'homepage = "https://github.com/ExMarius/HorizonMods"\n'
        'issues = "https://github.com/ExMarius/HorizonMods/issues"\n'
        'api = "0.2"\n'
        'side = "both"\n'
        'capabilities = ["registries"]\n',
        encoding="utf-8",
    )

def build() -> None:
    if CONTENT.exists():
        shutil.rmtree(CONTENT)
    CONTENT.mkdir(parents=True)

    n_tex = vp.paint_block_textures(CONTENT / "assets/vehicleuke/textures/block")
    n_icons = vp.paint_item_icons(CONTENT / "assets/vehicleuke/textures/item")

    # hero block models (UV x4)
    for out_name, src in HERO_SOURCES.items():
        write_json(CONTENT / f"assets/vehicleuke/models/block/{out_name}.json",
                   remap_hero(src, TEXTURE_SCALE))

    # fleet: remaining cube models/textures/icons + items/langs/recipes/tab
    fleet.apply_fleet(CONTENT, CONTENT / "assets/vehicleuke/textures/block")
    fleet.emit_items_and_langs(CONTENT)
    fleet.emit_recipes(CONTENT)

    emit_manifest()

    # package .hmod (icon at archive root, added after the content check)
    icon_tmp = MOD_DIR / ".icon-build.png"
    vp.paint_mod_icon(icon_tmp)
    files: dict[str, bytes] = {}
    for p in sorted(CONTENT.rglob("*")):
        if p.is_file():
            files[p.relative_to(CONTENT).as_posix()] = p.read_bytes()
    files["icon.png"] = icon_tmp.read_bytes()
    icon_tmp.unlink()
    DIST.mkdir(parents=True, exist_ok=True)
    out = DIST / "vehicleuke.hmod"
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, payload in sorted(files.items()):
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            info.create_system = 3
            zf.writestr(info, payload)
    sha = hashlib.sha256(out.read_bytes()).hexdigest()
    print(json.dumps({
        "block_textures_painted_hd": n_tex,
        "item_icons_painted_hd": n_icons,
        "items": len(fleet.ITEMS),
        "content_files": len(files),
        "hmod": {"path": str(out.relative_to(ROOT)), "size_bytes": out.stat().st_size, "sha256": sha},
    }, indent=2))

if __name__ == "__main__":
    build()
