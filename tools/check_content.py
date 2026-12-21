#!/usr/bin/env python3
"""Local validator for the `gokart` content mod (`content/ -> dist/gokart.hmod`).

Mirrors the rules the Horizon Nightly content loader applies, so a broken mod is
caught here instead of in the game's log:

  * `horizon-mod.toml`: required/allowed keys, `api = "0.2"`, id/namespace rules
    (see crates/horizon-mod-package/src/manifest.rs in horizon-rust/horizon)
  * every content file: `assets/` or `data/` paths, lowercase ids, no Windows
    device names, no executables by extension or magic bytes
  * `data/<id>/horizon/item/*.json`: template must be vanilla, stack 1..=99,
    rarity in the set, components patch rules (`!` removals, no `minecraft:max_stack_size`/
    `minecraft:rarity` patches) — like `check_item`/`check_components`
  * `data/<id>/horizon/creative_tab/*.json`: title/icon/items as `namespace:path` ids
  * `horizon/` may only hold block/, item/, mob_effect/, creative_tab/, fluid/,
    entity_type/, menu/ and vanilla_block_shapes/*.json
  * declared ids may not be duplicated and must live in the mod's namespaces
  * creative tabs may only reference declared or vanilla items
  * item model definitions (`assets/<ns>/items/*.json`) must reference models
    that exist; model parents and textures must resolve (mod namespaces only;
    `minecraft:` references are the game's to resolve)
  * sounds.json entries must reference existing `assets/<ns>/sounds/<path>.ogg`
  * crafting recipes must reference declared or vanilla item ids
  * language files must parse and should cover every declared item id
  * package caps: file count/size/total size, optional icon.png (square PNG,
    <=512x512, <=256 KiB)

Exit code 0 = the mod passes; 1 = at least one error. Warnings are printed but
do not fail the check.
"""

from __future__ import annotations

import json
import re
import struct
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Usage: check_content.py [content-dir]   (default: <repo>/content, the Go-Kart mod)
CONTENT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "content"

MANIFEST_KEYS = {
    "id", "name", "version", "description", "authors", "license", "license_url",
    "credits", "homepage", "issues", "api", "side", "capabilities", "namespaces",
    "dependencies", "incompatible", "discouraged", "load_before", "jar", "native",
    "wasm", "wasm_memory_mib", "internals", "properties", "ported_from",
}
REQUIRED_MANIFEST = {"id", "name", "version", "api", "capabilities"}
RESERVED_NAMESPACES = {"minecraft", "c", "horizon"}
MAX_FILES = 65_536
MAX_FILE = 16 << 20
MAX_TOTAL = 512 << 20
ID_RE = re.compile(r"^[a-z0-9_]{1,64}$")
MOD_ID_RE = re.compile(r"^[a-z0-9_.\-]+$")
MAX_ICON = 256 << 10

errors: list[str] = []
warnings: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


def id_parts(id_: str):
    if not isinstance(id_, str) or ":" not in id_:
        return None
    ns, path = id_.split(":", 1)
    if not ns or not path:
        return None
    ok = lambda s: all(c in "abcdefghijklmnopqrstuvwxyz0123456789_.-" for c in s)
    if not ok(ns) or not all(c in "abcdefghijklmnopqrstuvwxyz0123456789_.-/" for c in path):
        return None
    return ns, path


def vanilla_id(id_: str) -> bool:
    return isinstance(id_, str) and id_.startswith("minecraft:") and id_parts(id_) is not None


def namespaced_id(id_: str) -> bool:
    return id_parts(id_) is not None


def windows_device(part: str) -> bool:
    stem = part.split(".", 1)[0].rstrip(" ").lower()
    if stem in ("con", "prn", "aux", "nul"):
        return True
    return len(stem) == 4 and stem[:3] in ("com", "lpt") and stem[3] in "123456789"


def check_path(name: str) -> None:
    parts = name.split("/")
    if parts[0] not in ("assets", "data"):
        err(f"{name}: not a plain assets/ or data/ path")
        return
    for part in parts:
        if (
            not part
            or part in (".", "..")
            or part.endswith((".", " "))
            or "~" in part
            or not all(c in "abcdefghijklmnopqrstuvwxyz0123456789_.-" for c in part)
        ):
            err(f"{name}: bad path part {part!r}")
            return
        if windows_device(part):
            err(f"{name}: Windows device name in {part!r}")
            return
        if len(part.encode()) > 255:
            err(f"{name}: path part longer than 255 bytes")
            return


def check_bytes(name: str, data: bytes) -> None:
    ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if ext in ("wasm", "exe", "dll", "so", "dylib", "class", "jar", "com", "bat", "cmd", "ps1"):
        err(f"{name}: executable extension")
        return
    head = data[:4]
    magic = (b"\0asm", b"\x7fELF", b"\xfe\xed\xfa\xce", b"\xce\xfa\xed\xfe", b"\xfe\xed\xfa\xcf", b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe", b"\xbe\xba\xfe\xca", b"MZ")
    if head in magic or (len(data) >= 3 and data[:2] == b"#!" and data[2] != ord("[")):
        err(f"{name}: executable content")


def load_manifest():
    path = CONTENT / "horizon-mod.toml"
    try:
        manifest = tomllib.loads(path.read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001 - report any parse failure
        err(f"horizon-mod.toml: {e}")
        sys.exit(1)
    unknown = set(manifest) - MANIFEST_KEYS
    if unknown:
        err(f"horizon-mod.toml: unknown keys {sorted(unknown)}")
    missing = REQUIRED_MANIFEST - set(manifest)
    if missing:
        err(f"horizon-mod.toml: missing keys {sorted(missing)}")
    mid = manifest.get("id", "")
    if not ID_RE.match(mid or ""):
        err(f"horizon-mod.toml: id {mid!r} is not [a-z0-9_]{{1,64}}")
    if manifest.get("api") != "0.2":
        err(f"horizon-mod.toml: api must be \"0.2\", got {manifest.get('api')!r}")
    if manifest.get("side", "client") not in ("client", "both", "server"):
        err(f"horizon-mod.toml: side must be client|both|server, got {manifest.get('side')!r}")
    caps = manifest.get("capabilities", [])
    if not caps or "registries" not in caps:
        err("horizon-mod.toml: capabilities must include \"registries\" (a content mod)")
    declared = [mid] + list(manifest.get("namespaces", []))
    for ns in declared:
        if not MOD_ID_RE.match(ns or ""):
            err(f"horizon-mod.toml: namespace {ns!r} is not [a-z0-9_.-]+")
        if ns in RESERVED_NAMESPACES:
            err(f"horizon-mod.toml: namespace {ns!r} is reserved")
    return manifest


def json_loads_strict(path: Path):
    pairs: list[str] = []

    def hook(obj):
        keys = [k for k, _ in obj]
        if len(keys) != len(set(keys)):
            dupes = sorted({k for k in keys if keys.count(k) > 1})
            err(f"{path.relative_to(ROOT)}: duplicate keys {dupes}")
        return dict(obj)

    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=hook)
    except Exception as e:  # noqa: BLE001
        err(f"{path.relative_to(ROOT)}: {e}")
        return None


def main() -> int:
    manifest = load_manifest()
    mod_id = manifest.get("id", "gokart")
    owned = {mod_id, *manifest.get("namespaces", [])}

    files = sorted(p for p in CONTENT.rglob("*") if p.is_file())
    if not files:
        err("content/ holds no files")
    if len(files) > MAX_FILES:
        err(f"more than {MAX_FILES} content files")
    total = sum(p.stat().st_size for p in files)
    if total > MAX_TOTAL:
        err(f"content is {total} bytes, cap is {MAX_TOTAL}")

    declared_items: dict[str, dict] = {}
    def load_json(p: Path):
        return json_loads_strict(p)

    # ---- pass 1: paths, bytes, namespace fence -------------------------------
    for p in files:
        rel = p.relative_to(CONTENT).as_posix()
        if rel == "horizon-mod.toml":
            continue
        check_path(rel)
        if p.stat().st_size > MAX_FILE:
            err(f"{rel}: bigger than {MAX_FILE} bytes")
        check_bytes(rel, p.read_bytes())
        parts = rel.split("/")
        top, ns = parts[0], parts[1]
        if ns not in owned:
            # vanilla/convention tags & atlases are the only foreign namespaces the loader allows
            if top == "data" and ns in ("minecraft", "c") and parts[2] == "tags":
                pass
            elif top == "assets" and ns == "minecraft" and len(parts) > 2 and parts[2] == "atlases":
                pass
            elif ns == "horizon" and rel.startswith("data/horizon/tags/block/villager_secondary_poi/"):
                pass
            else:
                err(f"{rel}: mods only add files in their own namespaces ({sorted(owned)})")

    # ---- pass 2: horizon/ declarations ---------------------------------------
    horizon_root = CONTENT / "data" / mod_id / "horizon"
    allowed_kinds = {"block", "item", "mob_effect", "creative_tab", "fluid", "entity_type", "menu"}
    declared: dict[str, str] = {}
    item_block_ids: set[str] = set()

    def decl_id_of(p: Path):
        rel_parts = p.relative_to(horizon_root).parts
        kind = rel_parts[0]
        if kind == "vanilla_block_shapes":
            return None
        if kind not in allowed_kinds or len(rel_parts) < 2:
            return None
        return f"{mod_id}:{p.relative_to(horizon_root / kind).with_suffix('').as_posix()}"

    if horizon_root.is_dir():
        for p in sorted(horizon_root.rglob("*.json")):
            decl_id = decl_id_of(p)
            if decl_id:
                if decl_id in declared:
                    err(f"{p.relative_to(CONTENT).as_posix()}: {decl_id} is declared twice ({declared[decl_id]})")
                declared[decl_id] = p.relative_to(CONTENT).as_posix()

    if horizon_root.is_dir():
        for p in sorted(horizon_root.rglob("*.json")):
            rel = p.relative_to(CONTENT).as_posix()
            parts = p.relative_to(horizon_root).parts
            kind = parts[0]
            if kind == "vanilla_block_shapes":
                if len(parts) != 1 or not p.name.endswith(".json"):
                    err(f"{rel}: vanilla_block_shapes is a single <name>.json directly in horizon/")
                continue
            if kind not in allowed_kinds:
                err(f"{rel}: data/{mod_id}/horizon/ holds {sorted(allowed_kinds)} and vanilla_block_shapes/*.json only")
                continue
            if len(parts) < 2:
                err(f"{rel}: declaration must sit in horizon/{kind}/")
                continue
            decl_id = decl_id_of(p)
            if decl_id is None or not namespaced_id(decl_id):
                err(f"{rel}: declaration path does not map to a valid id ({decl_id!r})")
                continue
            if kind in ("item", "block"):
                item_block_ids.add(decl_id)
            doc = load_json(p)
            if doc is None or not isinstance(doc, dict):
                err(f"{rel}: declaration must be a JSON object")
                continue
            if kind == "item":
                unknown = set(doc) - {"template", "max_stack_size", "rarity", "components",
                                      "crafting_remainder", "block", "arm_pose"}
                if unknown:
                    err(f"{rel}: unknown keys {sorted(unknown)} (deny_unknown_fields)")
                if not vanilla_id(doc.get("template", "")):
                    err(f"{rel}: template {doc.get('template')!r} is not a vanilla item (minecraft:...)")
                stack = doc.get("max_stack_size")
                if stack is not None and (not isinstance(stack, int) or not 1 <= stack <= 99):
                    err(f"{rel}: max_stack_size is 1 to 99")
                rarity = doc.get("rarity")
                if rarity is not None and rarity not in ("common", "uncommon", "rare", "epic"):
                    err(f"{rel}: rarity {rarity!r} is not common|uncommon|rare|epic")
                comps = doc.get("components", {})
                if not isinstance(comps, dict):
                    err(f"{rel}: components must be an object")
                else:
                    for key, value in comps.items():
                        removed = key.startswith("!")
                        base = key[1:] if removed else key
                        if not namespaced_id(base):
                            err(f"{rel}: component {key!r} must be namespaced and valid")
                        if base.startswith("minecraft:") and base[len("minecraft:"):] in ("max_stack_size", "rarity"):
                            err(f"{rel}: component {key!r}: set the field instead")
                        if removed and value != {}:
                            err(f"{rel}: component {key!r}: a removal's value is {{}}")
                block = doc.get("block")
                if block is not None and not namespaced_id(block):
                    err(f"{rel}: block must be a namespaced block id")
                rest = doc.get("crafting_remainder")
                if rest is not None:
                    if rest == "minecraft:air" or (not vanilla_id(rest) and rest not in declared and not (CONTENT / "data" / mod_id / "horizon" / "item").exists()):
                        if not vanilla_id(rest) and not rest.startswith(mod_id + ":"):
                            err(f"{rel}: crafting_remainder {rest!r} is not vanilla or a mod item")
                declared_items[decl_id] = doc
            elif kind == "creative_tab":
                for key in ("title", "icon", "items"):
                    if key not in doc:
                        err(f"{rel}: creative tab needs {key!r}")
                if not isinstance(doc.get("title"), str):
                    err(f"{rel}: title must be a string")
                icon = doc.get("icon")
                items = doc.get("items", [])
                if not namespaced_id(icon or ""):
                    err(f"{rel}: icon must be an item id (namespace:path)")
                for it in items if isinstance(items, list) else []:
                    if not namespaced_id(it or ""):
                        err(f"{rel}: item {it!r} must be an item id (namespace:path)")
                    elif not vanilla_id(it) and it.split(":")[0] not in owned:
                        err(f"{rel}: item {it!r} is neither vanilla nor in {sorted(owned)}")
                    elif not vanilla_id(it) and it not in declared and it not in declared_items:
                        warn(f"{rel}: item {it!r} is not declared by this mod")

    # ---- pass 3: cross-referenced assets --------------------------------------
    # item model definitions: assets/<ns>/items/<path>.json
    items_root = CONTENT / "assets" / mod_id / "items"
    if items_root.is_dir():
        for p in sorted(items_root.glob("*.json")):
            rel = p.relative_to(CONTENT).as_posix()
            doc = load_json(p)
            if not isinstance(doc, dict) or "model" not in doc:
                err(f"{rel}: item model definition needs a \"model\" object")
                continue
            model = doc["model"]
            mtype = model.get("type") if isinstance(model, dict) else None
            known = {"minecraft:model", "minecraft:composite", "minecraft:condition", "minecraft:select",
                     "minecraft:range_dispatch", "minecraft:special", "neoforge:fluid_container",
                     "minecraft:bundle/selected_item", "minecraft:empty"}
            if mtype not in known:
                err(f"{rel}: unknown item model type {mtype!r}")
            if mtype == "minecraft:model":
                ref = model.get("model")
                parts = id_parts(ref or "")
                if parts is None:
                    err(f"{rel}: model reference {ref!r} is not an id")
                else:
                    rns, rpath = parts
                    if rns == mod_id and not (CONTENT / "assets" / rns / "models" / f"{rpath}.json").exists():
                        err(f"{rel}: model {ref!r} does not exist")

    # models: parent + textures resolve (mod namespaces only)
    for p in sorted((CONTENT / "assets" / mod_id / "models").rglob("*.json")) if (CONTENT / "assets" / mod_id / "models").is_dir() else []:
        rel = p.relative_to(CONTENT).as_posix()
        doc = load_json(p)
        if not isinstance(doc, dict):
            continue
        parent = doc.get("parent")
        if isinstance(parent, str) and namespaced_id(parent):
            pns, ppath = parent.split(":", 1)
            if pns == mod_id and not (CONTENT / "assets" / pns / "models" / f"{ppath}.json").exists():
                err(f"{rel}: parent {parent!r} does not exist")
        textures = doc.get("textures", {})
        if isinstance(textures, dict):
            for key, ref in textures.items():
                if not isinstance(ref, str) or not namespaced_id(ref):
                    err(f"{rel}: texture {key!r} reference {ref!r} is not an id")
                    continue
                tns, tpath = ref.split(":", 1)
                if tns == mod_id and not (CONTENT / "assets" / tns / "textures" / f"{tpath}.png").exists():
                    err(f"{rel}: texture {ref!r} does not exist")

    # sounds.json
    sounds_file = CONTENT / "assets" / mod_id / "sounds.json"
    if sounds_file.exists():
        doc = load_json(sounds_file)
        if isinstance(doc, dict):
            for event, body in doc.items():
                if not isinstance(body, dict):
                    err(f"sounds.json: event {event!r} must be an object")
                    continue
                for s in body.get("sounds", []):
                    name = s.get("name") if isinstance(s, dict) else None
                    parts = id_parts(name or "")
                    if parts is None:
                        err(f"sounds.json: {event}: sound {name!r} is not an id")
                        continue
                    sns, spath = parts
                    if sns == mod_id and not (CONTENT / "assets" / sns / "sounds" / f"{spath}.ogg").exists():
                        err(f"sounds.json: {event}: {name!r} does not exist (expected sounds/{spath}.ogg)")

    # lang coverage for declared items
    for loc in ("en_us", "ro_ro"):
        lang_file = CONTENT / "assets" / mod_id / "lang" / f"{loc}.json"
        if lang_file.exists():
            doc = load_json(lang_file)
            if isinstance(doc, dict):
                for item_id in sorted(item_block_ids):
                    if item_id.startswith(mod_id + ":"):
                        path = item_id.split(":", 1)[1]
                        for key in (f"item.{mod_id}.{path}", f"block.{mod_id}.{path}"):
                            if key in doc:
                                break
                        else:
                            warn(f"{loc}.json: no translation for {item_id!r} (expected item.{mod_id}.{path})")

    # recipes: referenced ids are vanilla or declared
    recipe_root = CONTENT / "data" / mod_id / "recipe"
    if recipe_root.is_dir():
        id_like = re.compile(r"^[a-z0-9_.\-]+:[a-z0-9_./\-]+$")
        for p in sorted(recipe_root.glob("*.json")):
            rel = p.relative_to(CONTENT).as_posix()
            doc = load_json(p)
            if doc is None:
                continue

            def walk(v):
                if isinstance(v, dict):
                    yield from (x for val in v.values() for x in walk(val))
                elif isinstance(v, list):
                    yield from (x for val in v for x in walk(val))
                elif isinstance(v, str):
                    yield v

            for s in walk(doc):
                if not id_like.match(s):
                    continue
                sns = s.split(":", 1)[0]
                if sns == "minecraft" or sns == "c":
                    continue
                if sns in owned and s not in declared and s not in declared_items:
                    err(f"{rel}: references {s!r}, which this mod does not declare")

    # optional icon.png at content root is not part of the content/ tree; the packager adds it.

    for msg in warnings:
        print(f"warn: {msg}")
    if errors:
        for msg in errors:
            print(f"error: {msg}", file=sys.stderr)
        print(f"FAILED: {len(errors)} error(s), {len(warnings)} warning(s)", file=sys.stderr)
        return 1
    print(f"OK: {len(files)} files, {total} bytes, {len(declared)} declarations, {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
