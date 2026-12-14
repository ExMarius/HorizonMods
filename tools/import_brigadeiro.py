"""Export the CC0 kayquer "Brigadeiro 1.8" street hatchback into Horizon's NeoForge OBJ loader.

Source: `downloads/kayquer-rally-cars/street_hatchback_brigadeiro.glb`
(GitHub `kayquer/rally-cars-low-poly-3d-models`, license CC0-1.0).
Only the body is exported; the four in-game animated wheels and the `Shadow`
plane stay out. Scale is 1 unit = 1 m = 1 block, model centered on (0.5, y, 0.5)
like the Quaternius sports car, front at +Z, min body height kept absolute so the
car stands on its wheels.

Generates:
  - content/assets/gokart/models/block/brigadeiro.obj (+ .mtl, real UVs)
  - content/assets/gokart/models/block/brigadeiro_body.json (default white paint)
  - content/assets/gokart/models/block/brigadeiro_mesh_00..15.json (paint variants)
  - content/assets/gokart/textures/block/brigadeiro_body_00..15.png (recolored)
  - content/assets/gokart/textures/block/brigadeiro_plate.png (source plate)
  - content/assets/gokart/textures/block/brigadeiro_chrome.png, brigadeiro_seat.png
"""
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'downloads' / 'kayquer-rally-cars' / 'street_hatchback_brigadeiro.glb'
BASE = ROOT / 'content' / 'assets' / 'gokart'
MODEL_DIR = BASE / 'models' / 'block'
TEX_DIR = BASE / 'textures' / 'block'
# Same 16 paint colors as the Quaternius sports car (import_quaternius.py).
COLORS = [0xF4F6F8, 0xF07618, 0xC846B8, 0x3AAFD9, 0xF8C628, 0x70C926,
          0xED80A6, 0x464C54, 0xA2A8B0, 0x189C9D, 0x8432B8, 0x2E54C4,
          0x825232, 0x2E7D32, 0xE03430, 0x22252A]
SLOTS = ('body', 'glass', 'housing', 'black', 'chrome', 'plate',
         'headlights', 'taillights', 'headliner', 'seat')


def load_glb(path):
    raw = path.read_bytes()
    magic, version, length = struct.unpack_from('<4sII', raw, 0)
    if (magic, version, length) != (b'glTF', 2, len(raw)):
        raise ValueError('Invalid GLB')
    json_len, json_type = struct.unpack_from('<I4s', raw, 12)
    doc = json.loads(raw[20:20 + json_len])
    offset = 20 + json_len
    bin_len, bin_type = struct.unpack_from('<I4s', raw, offset)
    binary = raw[offset + 8:offset + 8 + bin_len]

    def accessor(index):
        acc = doc['accessors'][index]
        view = doc['bufferViews'][acc['bufferView']]
        kind = {5126: 'f', 5123: 'H', 5125: 'I'}[acc['componentType']]
        n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[acc['type']]
        fmt = '<' + kind * n
        size = struct.calcsize(fmt)
        stride = view.get('byteStride', size)
        start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
        return [struct.unpack_from(fmt, binary, start + i * stride) for i in range(acc['count'])]

    return doc, accessor


def world_transform(node):
    m = np.eye(4)
    if 'matrix' in node:
        m = np.array(node['matrix'], dtype=np.float64).reshape(4, 4).T
        return m
    t = node.get('translation', [0.0, 0.0, 0.0])
    r = node.get('rotation', [0.0, 0.0, 0.0, 1.0])
    s = node.get('scale', [1.0, 1.0, 1.0])
    x, y, z, w = r
    rot = np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 0.0],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 0.0],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y), 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ])
    trs = np.eye(4)
    trs[:3, :3] = rot[:3, :3] @ np.diag(s)
    trs[:3, 3] = t
    return trs.astype(np.float64)


def build_parts(doc, accessor):
    parts = []

    def walk(index, parent):
        node = doc['nodes'][index]
        transform = parent @ world_transform(node)
        mesh = node.get('mesh')
        if mesh is not None:
            gname = node.get('name', '')
            if not gname.lower().startswith(('wheel', 'shadow')):
                for primitive in doc['meshes'][mesh]['primitives']:
                    assert primitive.get('mode', 4) == 4
                    material = doc['materials'][primitive['material']]['name'].lower()
                    assert material in SLOTS, material
                    parts.append((gname, material, primitive, transform))
        for child in node.get('children', []):
            walk(child, transform)

    for root in doc['scenes'][doc.get('scene', 0)]['nodes']:
        walk(root, np.eye(4))
    return parts


def main():
    doc, accessor = load_glb(SOURCE)
    parts = build_parts(doc, accessor)
    out = ['# Brigadeiro 1.8 body (CC0), converted from the kayquer GLB.',
           'mtllib brigadeiro.mtl']
    first = 1
    tri_count = 0
    bbox_min = np.array([np.inf, np.inf, np.inf])
    bbox_max = -bbox_min
    for gname, material, primitive, T in parts:
        positions = accessor(primitive['attributes']['POSITION'])
        uvs = accessor(primitive['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in primitive['attributes'] else None
        indices = accessor(primitive['indices'])
        M = T[:3, :3]
        t = T[:3, 3]
        world = np.array(positions, dtype=np.float64) @ M.T + t
        bbox_min = np.minimum(bbox_min, world.min(0))
        bbox_max = np.maximum(bbox_max, world.max(0))
        out += ['o ' + gname, 'usemtl ' + material]
        for x, y, z in world:
            out.append(f'v {x + 0.5:.6f} {y:.6f} {z + 0.5:.6f}')
        if uvs is not None:
            for u, v in uvs:
                # Keep glTF V verbatim; Minecraft's loader treats V=0 as the TOP
                # of the image, so the model JSONs enable "flip_v" (the City Bus
                # loader precedent) — that combination == rendering with
                # row=(1 - v) * (h - 1), which keeps the livery and plate art
                # in their authored orientation.
                out.append(f'vt {u:.6f} {v:.6f}')
        else:
            out.append('vt 0.5 0.5')
        for i in range(0, len(indices), 3):
            a, b, c = (first + indices[i + k][0] for k in range(3))
            if uvs is not None:
                out.append(f'f {a}/{a} {b}/{b} {c}/{c}')
            else:
                out.append(f'f {a}/{first} {b}/{first} {c}/{first}')
        first += len(positions)
        tri_count += len(indices) // 3
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    (MODEL_DIR / 'brigadeiro.obj').write_text('\n'.join(out) + '\n')
    (MODEL_DIR / 'brigadeiro.mtl').write_text(''.join(
        f'newmtl {slot}\nmap_Kd #{slot}\n' for slot in SLOTS) + '\n')
    print(f'obj: {tri_count} tris, {first - 1} verts, bbox min {bbox_min.round(3)} max {bbox_max.round(3)}')

    # --- textures -----------------------------------------------------------
    # Pull the embedded source images out of the GLB.
    raw = SOURCE.read_bytes()
    json_len, _ = struct.unpack_from('<I4s', raw, 12)
    offset = 20 + json_len
    bin_len, _ = struct.unpack_from('<I4s', raw, offset)
    binary = raw[offset + 8:offset + 8 + bin_len]
    images = {}
    for img in doc.get('images', []):
        view = doc['bufferViews'][img['bufferView']]
        start = view.get('byteOffset', 0)
        images[img['name']] = binary[start:start + view['byteLength']]
    import io
    body_src = Image.open(io.BytesIO(images['street_hatchback_brigadeiro_body'])).convert('RGB')
    plate_src = Image.open(io.BytesIO(images['street_hatchback_brigadeiro_plate'])).convert('RGBA')
    print('body texture', body_src.size, 'plate texture', plate_src.size)

    # Recolor: pixels close to the dominant base-coat color get the paint color,
    # shading (per-pixel luminance vs the base coat) is preserved.
    arr = np.asarray(body_src, dtype=np.float64)
    flat = arr.reshape(-1, 3)
    # dominant color via quantization
    keys = (flat // 16 * 16).astype(np.int64)
    uniq, counts = np.unique(keys, axis=0, return_counts=True)
    dominant = uniq[counts.argmax()].astype(np.float64) + 8.0
    print('dominant body base-coat color:', dominant.round(1))
    dist = np.linalg.norm(arr - dominant, axis=2)
    lum = np.clip((arr @ np.array([0.2126, 0.7152, 0.0722])) / max(float(dominant @ np.array([0.2126, 0.7152, 0.0722])), 1e-6), 0.35, 1.45)
    mask = dist < 72.0
    for i, rgb in enumerate(COLORS):
        target = np.array([(rgb >> 16) & 255, (rgb >> 8) & 255, rgb & 255], dtype=np.float64)
        recolored = arr.copy()
        shaded = target[None, None, :] * lum[:, :, None]
        recolored[mask] = shaded[mask]
        Image.fromarray(np.clip(recolored, 0, 255).astype(np.uint8)).save(
            TEX_DIR / f'brigadeiro_body_{i:02}.png')
    plate_src.save(TEX_DIR / 'brigadeiro_plate.png')
    # Small generated solids for slots we don't ship from the source.
    write_solid = lambda name, rgba: Image.new('RGBA', (16, 16), rgba).save(TEX_DIR / name)
    write_solid('brigadeiro_chrome.png', (200, 205, 213, 255))
    write_solid('brigadeiro_seat.png', (228, 223, 208, 255))

    slot_textures = {
        'body': 'gokart:block/brigadeiro_body_{:02d}',
        'glass': 'gokart:block/sport_window',
        'housing': 'gokart:block/sport_trim',
        'black': 'gokart:block/sport_trim',
        'chrome': 'gokart:block/brigadeiro_chrome',
        'plate': 'gokart:block/brigadeiro_plate',
        'headlights': 'gokart:block/sport_head',
        'taillights': 'gokart:block/sport_tail',
        'headliner': 'gokart:block/sport_trim',
        'seat': 'gokart:block/brigadeiro_seat',
    }
    for i in range(16):
        textures = {slot: (tpl.format(i) if '{' in tpl else tpl) for slot, tpl in slot_textures.items()}
        model = {'loader': 'neoforge:obj', 'model': 'gokart:models/block/brigadeiro.obj',
                 'shade_quads': True, 'flip_v': True, 'textures': textures}
        (MODEL_DIR / f'brigadeiro_mesh_{i:02}.json').write_text(json.dumps(model, indent=2) + '\n')
    default = json.loads((MODEL_DIR / 'brigadeiro_mesh_00.json').read_text())
    (MODEL_DIR / 'brigadeiro_body.json').write_text(json.dumps(default, indent=2) + '\n')
    print('textures and model JSONs written')


if __name__ == '__main__':
    main()
