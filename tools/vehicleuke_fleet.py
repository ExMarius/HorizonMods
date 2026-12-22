#!/usr/bin/env python3
"""VehicleUke fleet: reuses this repo's ORIGINAL geometry (our work only),
re-namespaced and merged where needed. Excludes OBJ/NeoForge-loader models
(supercar, brigadeiro) — Horizon Nightly content mods are cube JSON models."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GOKART = ROOT / "content/assets/gokart"           # our Go-Kart mod assets (original work)
GOKART_DATA = ROOT / "content/data/gokart"        # our Go-Kart mod data (recipes)
DACIA = ROOT / "exports/dacia-logan-editor/assets/daciapolice"   # our police Logan
UTB = ROOT / "vehicle-plugin-horizon/next-vehicle/utb/assets"    # our tractor & trailers

# ---- geometry sources, applied AFTER hero models (same policy, no UV scale) ----
# (source file, namespace remap pairs)
CUBES = [
    (GOKART / "models/block/atv_body.json", []),
    (GOKART / "models/block/quad_bike_body.json", []),
    (GOKART / "models/block/quad_handlebars.json", []),
    (GOKART / "models/block/go_kart_steering_wheel.json", []),
    (GOKART / "models/block/off_roader_body.json", []),
    (GOKART / "models/block/muscle_car_body.json", []),
    (GOKART / "models/block/street_coupe_body.json", []),
    (GOKART / "models/block/city_suv_body.json", []),
    (GOKART / "models/block/taxi_body.json", []),
    (GOKART / "models/block/ambulance_body.json", []),
    (GOKART / "models/block/smurd_body.json", []),
    (GOKART / "models/block/fire_truck_body.json", []),
    (GOKART / "models/block/engine_iron.json", []),
    (GOKART / "models/block/engine_gold.json", []),
    (GOKART / "models/block/engine_diamond.json", []),
    (GOKART / "models/block/siren_red.json", []),
    (GOKART / "models/block/siren_blue.json", []),
    (DACIA / "models/item/body.json", [("daciapolice:item/", "vehicleuke:block/")]),   # -> logan_politie_body.json (overwrites hero ref)
    (UTB / "tractor_trailer_body.json", [("vehicle:item/", "vehicleuke:block/")]),     # small trailer
]
MERGE_RM5T = [UTB / f"tractor_trailer_modern_{part}.json" for part in ("body", "drawbar", "front", "axle")]

NS_REMAP = [("gokart:block/", "vehicleuke:block/"), ("gokart:item/", "vehicleuke:block/"),
            ("vehicle:item/", "vehicleuke:block/"), ("vehicle:block/", "vehicleuke:block/"),
            ("daciapolice:item/", "vehicleuke:block/")]

# items NOT carried over (OBJ loader / not our vehicle JSON for Horizon)
EXCLUDED = {"supercar", "brigadeiro", "police_car"}  # police_car -> renamed logan_politie
RENAME = {"police_car": "logan_politie"}

def remap_ref(ref: str, extra: list[tuple[str, str]]) -> str:
    for old, new in list(NS_REMAP) + list(extra):
        if ref.startswith(old):
            return new + ref[len(old):]
    return ref

def remap_model(path: Path, extra: list[tuple[str, str]], uv_scale: float = 1.0) -> dict:
    doc = json.loads(path.read_text(encoding="utf-8"))
    doc["textures"] = {k: remap_ref(v, extra) for k, v in doc.get("textures", {}).items()}
    for element in doc.get("elements", []):
        for face in element.get("faces", {}).values():
            uv = face.get("uv")
            if isinstance(uv, list) and len(uv) == 4 and uv_scale != 1.0:
                face["uv"] = [v * uv_scale for v in uv]
    return doc

def write_json(path: Path, doc) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

# ---- item metadata (from the original Go-Kart mod declarations) -------------
# id: (rarity, max_stack_size, en, ro)
ITEMS = {
    "go_kart":       ("uncommon", 1, "Go-Kart", "Go-Kart"),
    "logan_politie": ("epic",     1, "Dacia Logan Poliția", "Autospecială Poliția Română"),
    "utb_650":       ("uncommon", 1, "UTB 650", "UTB 650"),
    "quad_bike":     ("uncommon", 1, "Quad Bike (ATV)", "ATV Quad Bike"),
    "atv":           ("uncommon", 1, "Utility ATV", "ATV utilitar"),
    "off_roader":    ("rare",     1, "4x4 Off-Roader", "Off-Roader 4x4"),
    "muscle_car":    ("rare",     1, "Muscle Car", "Muscle Car"),
    "street_coupe":  ("rare",     1, "Street Coupe", "Coupé Urban"),
    "city_suv":      ("rare",     1, "City SUV", "SUV Urban"),
    "taxi":          ("rare",     1, "Taxi", "Taxi"),
    "ambulance":     ("rare",     1, "Romanian Ambulance", "Ambulanță Română"),
    "smurd":         ("rare",     1, "SMURD Rescue Ambulance", "Ambulanță SMURD"),
    "fire_truck":    ("rare",     1, "Fire Engine", "Autospecială de Pompieri"),
    "remorca_mica":  ("common",   1, "Small Utility Trailer (RM2)", "Remorcă mică RM2"),
    "remorca_rm5t":  ("uncommon", 1, "RM-5T Tandem Trailer", "Remorcă RM-5T"),
    "small_engine_iron":    ("common",   1, "Small Iron Engine", "Motor Mic de Fier"),
    "small_engine_gold":    ("uncommon", 1, "Small Gold Engine", "Motor Mic de Aur"),
    "small_engine_diamond": ("rare",     1, "Small Diamond Engine", "Motor Mic de Diamant"),
    "standard_wheel":("common",   16, "Standard Wheel", "Roată Standard"),
    "sports_wheel":  ("common",   16, "Sports Wheel", "Roată Sport"),
    "racing_wheel":  ("uncommon", 16, "Racing Slick Wheel", "Roată Racing Slick"),
    "wrench":        ("common",   1, "Vehicle Wrench", "Cheie Mecanică (Vehicule)"),
    "jerry_can":     ("common",   1, "Fuel Jerry Can", "Canistră de Combustibil"),
}
CREATIVE_ORDER = ["go_kart", "logan_politie", "utb_650", "quad_bike", "atv", "off_roader",
                  "city_suv", "street_coupe", "muscle_car", "taxi",
                  "ambulance", "smurd", "fire_truck",
                  "remorca_mica", "remorca_rm5t",
                  "small_engine_iron", "small_engine_gold", "small_engine_diamond",
                  "standard_wheel", "sports_wheel", "racing_wheel", "wrench", "jerry_can"]

def apply_fleet(content: Path, textures_dir: Path) -> None:
    models_dir = content / "assets/vehicleuke/models/block"

    # 1) cube models (no UV scale — fleet textures stay 16x16)
    for src, extra in CUBES:
        doc = remap_model(src, extra, 1.0)
        out_name = src.name
        if src.name == "body.json" and src.parent.name == "daciapolice" or src == DACIA / "models/item/body.json":
            out_name = "logan_politie_body.json"  # replaces hero's UV-scaled build
        if src == UTB / "tractor_trailer_body.json":
            out_name = "remorca_mica_body.json"
        if src == GOKART / "models/block/siren_red.json":
            out_name = "siren_red_block.json"
        if src == GOKART / "models/block/siren_blue.json":
            out_name = "siren_blue_block.json"
        write_json(models_dir / out_name, doc)

    # 2) RM-5T tandem trailer = merge the 4 part models (shared coordinate space)
    merged = {"credit": "VehicleUke", "textures": {}, "elements": []}
    for part in MERGE_RM5T:
        doc = remap_model(part, [("vehicle:item/", "vehicleuke:block/")], 1.0)
        for k, v in doc.get("textures", {}).items():
            merged["textures"].setdefault(k, v)
        merged["elements"].extend(doc.get("elements", []))
    write_json(models_dir / "remorca_rm5t_body.json", merged)

    # 3) 16x16 textures — skip files we painted in HD (never overwrite)
    DROP_TEXTURE = ("brigadeiro", "supercar", "prototype", "quaternius")
    sources = [GOKART / "textures/block", DACIA / "textures/item"]
    for src_dir in sources:
        for png in sorted(src_dir.glob("*.png")):
            if png.stem.lower().startswith(DROP_TEXTURE):
                continue
            dest = textures_dir / png.name
            if not dest.exists():
                shutil.copy2(png, dest)
    # source files are named without the utb_ prefix; models reference utb_* ids
    for src_name, dest_name in (("plate_trailer.png", "utb_plate_trailer.png"),
                                ("rm_green.png", "utb_rm_green.png"),
                                ("rm_dark.png", "utb_rm_dark.png"),
                                ("rm_hose_blue.png", "utb_rm_hose_blue.png"),
                                ("rm_rim.png", "utb_rm_rim.png")):
        src = UTB / "textures" / src_name
        dest = textures_dir / dest_name
        if src.exists() and not dest.exists():
            shutil.copy2(src, dest)

    # 4) 16x16 item icons — skip HD icons painted by the builder
    item_tex = content / "assets/vehicleuke/textures/item"
    DROP_ICON = {"police_car", "supercar", "brigadeiro"}
    for png in sorted((GOKART / "textures/item").glob("*.png")):
        stem = png.stem
        if RENAME.get(stem, stem) in ("logan_politie",):
            continue  # painted HD icon exists
        if stem in ("go_kart",):
            continue  # painted HD icon exists
        if stem in DROP_ICON:
            continue  # excluded items or renamed logan_police
        dest = item_tex / png.name
        if not dest.exists():
            shutil.copy2(png, dest)

def emit_items_and_langs(content: Path) -> None:
    for vid, (rarity, stack, en, ro) in ITEMS.items():
        write_json(content / f"data/vehicleuke/horizon/item/{vid}.json",
                   {"template": "minecraft:iron_ingot", "max_stack_size": stack, "rarity": rarity})
        write_json(content / f"assets/vehicleuke/items/{vid}.json",
                   {"model": {"type": "minecraft:model", "model": f"vehicleuke:item/{vid}"}})
        write_json(content / f"assets/vehicleuke/models/item/{vid}.json",
                   {"parent": "minecraft:item/generated", "textures": {"layer0": f"vehicleuke:item/{vid}"}})

    en = {"itemGroup.vehicleuke.vehicles": "VehicleUke",
          "vehicleuke.mod.description": "VehicleUke: HD original vehicles for Horizon — Go-Kart, Dacia Logan Poliția, UTB 650, trailers and more."}
    ro = {"itemGroup.vehicleuke.vehicles": "VehicleUke",
          "vehicleuke.mod.description": "VehicleUke: vehicule originale HD pentru Horizon — Go-Kart, Dacia Logan Poliția, UTB 650, remorci și multe altele."}
    for vid, (_, _, en_name, ro_name) in ITEMS.items():
        en[f"item.vehicleuke.{vid}"] = en_name
        ro[f"item.vehicleuke.{vid}"] = ro_name
    write_json(content / "assets/vehicleuke/lang/en_us.json", en)
    write_json(content / "assets/vehicleuke/lang/ro_ro.json", ro)

    write_json(content / "data/vehicleuke/horizon/creative_tab/vehicles.json",
               {"title": "VehicleUke", "icon": "vehicleuke:go_kart",
                "items": [f"vehicleuke:{v}" for v in CREATIVE_ORDER]})

def emit_recipes(content: Path) -> None:
    src_dir = GOKART_DATA / "recipe"
    out_dir = content / "data/vehicleuke/recipe"
    out_dir.mkdir(parents=True, exist_ok=True)
    EXCLUDED_REFS = ("vehicleuke:supercar", "vehicleuke:brigadeiro")
    for src in sorted(src_dir.glob("*.json")):
        if src.stem in EXCLUDED and src.stem != "police_car":
            continue  # drop recipes of OBJ-loader items
        text = src.read_text(encoding="utf-8").replace("gokart:", "vehicleuke:")
        doc = json.loads(text)
        if src.stem == "police_car":
            doc["result"]["id"] = "vehicleuke:logan_politie"
            write_json(out_dir / "logan_politie.json", doc)
            continue
        if any(ref in text for ref in EXCLUDED_REFS):
            continue  # references an item we do not ship
        write_json(out_dir / src.name, doc)
    # new VehicleUke-only recipes (vanilla + our parts)
    write_json(out_dir / "utb_650.json",
               {"type": "minecraft:crafting_shaped", "category": "transportation",
                "pattern": [" C ", "IRI", " C "],
                "key": {"C": "minecraft:copper_ingot", "I": "minecraft:iron_ingot", "R": "minecraft:redstone"},
                "result": {"id": "vehicleuke:utb_650", "count": 1}})
    write_json(out_dir / "remorca_mica.json",
               {"type": "minecraft:crafting_shaped", "category": "transportation",
                "pattern": ["W W", "IRI", "I I"],
                "key": {"W": "vehicleuke:standard_wheel", "I": "minecraft:iron_ingot", "R": "minecraft:redstone"},
                "result": {"id": "vehicleuke:remorca_mica", "count": 1}})
    write_json(out_dir / "remorca_rm5t.json",
               {"type": "minecraft:crafting_shaped", "category": "transportation",
                "pattern": ["W W", "IRI", "W W"],
                "key": {"W": "vehicleuke:standard_wheel", "I": "minecraft:iron_block", "R": "minecraft:redstone"},
                "result": {"id": "vehicleuke:remorca_rm5t", "count": 1}})
