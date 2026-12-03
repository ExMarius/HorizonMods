#!/usr/bin/env python3
"""Rebuild the four CL1000 tires as sixteen radial blocks per tire.

Retains the exported hub, wheel center, overall nominal radius, width, item
identity, animation and one display per wheel. The tread is a pixel texture,
not additional entities. The source pack is never overwritten. Minecraft
client validation is required; the preview is only an approximation.
"""
import copy
import io
import json
import math
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw
from build_nested_merges import permute, remap

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'assets'
SOURCE = ASSETS / 'cl1000-cereale-parts.zip'
TARGET = ASSETS / 'experimental-new-wheels' / 'cl1000-cereale-parts.zip'
MANIFEST = ASSETS / 'experimental-new-wheels' / 'cl1000-cereale-manifest.json'
WHEELS = ('0074', '0079', '0084', '0089')


def png(image):
    stream = io.BytesIO()
    image.save(stream, format='PNG', optimize=False)
    return stream.getvalue()


def textures():
    # Small pixel-art chevrons across the tire width. Each sector uses the
    # same image, so the pattern stays attached to the rotating tire.
    im = Image.new('RGBA', (64, 64), (27, 28, 25, 255))
    draw = ImageDraw.Draw(im)
    for y in (-32, 0, 32, 64):
        draw.line([(0, y + 4), (31, y + 17), (63, y + 4)], fill=(53, 55, 49, 255), width=6)
        draw.line([(0, y + 2), (31, y + 15), (63, y + 2)], fill=(67, 69, 61, 255), width=2)
    # Avoid perceptible noise or colored regions that could resemble paint.
    side = Image.new('RGBA', (16, 16), (32, 33, 29, 255))
    draw = ImageDraw.Draw(side)
    draw.line([(0, 2), (15, 2)], fill=(37, 38, 34, 255), width=1)
    return png(im), png(side)


def sector(half_width, radius, number):
    # North-facing block rotated by a multiple of 90 degrees baked into its
    # bounds, then one of vanilla's native -45..45 element rotations.
    quarter = (number + 2) // 4
    remainder = number - quarter * 4
    tangent = radius * math.tan(math.pi / 16) * 1.015
    lo = [-half_width, -tangent, -radius]
    hi = [half_width, tangent, -radius * .62]
    corners = [permute((x, y, z), quarter) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    face = lambda texture: {'texture': texture, 'uv': [0, 0, 16, 16]}
    faces = {'north': face('#tread'), 'east': face('#side'), 'west': face('#side'),
             'up': face('#side'), 'down': face('#side')}
    result = {'from': [8 + min(c[i] for c in corners) for i in range(3)],
              'to': [8 + max(c[i] for c in corners) for i in range(3)],
              'faces': remap(faces, quarter)}
    if remainder:
        result['rotation'] = {'origin': [8, 8, 8], 'axis': 'x', 'angle': remainder * 22.5, 'rescale': False}
    return result


def build():
    with zipfile.ZipFile(SOURCE) as archive:
        files = {name: archive.read(name) for name in archive.namelist()}
    tread, side = textures()
    files['assets/vehicle/textures/item/combina/cereale/t6.png'] = tread
    files['assets/vehicle/textures/item/combina/cereale/t7.png'] = side
    # The original hub texture has a gray square around the circular rim.
    # Cut away only that square, allowing a true dark sidewall directly behind.
    atlas = Image.open(io.BytesIO(files['assets/vehicle/textures/item/combina/cereale/t1.png'])).convert('RGBA')
    for index, bounds in ((8, (240, 871, 265, 896)), (9, (74, 630, 91, 647))):
        rim = atlas.crop(bounds).resize((64, 64), Image.Resampling.NEAREST)
        pixels = rim.load()
        for y in range(64):
            for x in range(64):
                if (x - 31.5) ** 2 + (y - 31.5) ** 2 > 30.5 ** 2:
                    pixels[x, y] = (0, 0, 0, 0)
        files[f'assets/vehicle/textures/item/combina/cereale/t{index}.png'] = png(rim)
    for number in WHEELS:
        prefix = 'assets/vehicle/models/item/combina_cereale_' + number
        old = json.loads(files[prefix + '.json'])
        base = json.loads(files[prefix + '_paint_base.json'])
        overlay = json.loads(files[prefix + '_paint_overlay.json'])
        hub = old['elements'][0]
        # The source tire's northmost block supplies its original bounds.
        sample = old['elements'][1]
        radius = 8 - sample['from'][2]
        half_width = (sample['to'][0] - sample['from'][0]) / 2
        sectors = [sector(half_width, radius, i) for i in range(16)]
        # Preserve the existing paint overlay of the original hub only;
        # new tires are dark rubber, without dye/tint.
        overlay['elements'] = [e for e in overlay['elements'] if e['from'] == hub['from'] and e['to'] == hub['to']]
        if len(overlay['elements']) != 1:
            raise ValueError(f'{number}: cannot identify painted hub')
        # Place the dark sidewalls almost flush with both outside tire edges.
        # A transparent circular rim face sits slightly ahead of that surface.
        fill_radius = .67 * radius
        inset = min(.006, half_width * .02)
        outer_corner = 'from' if number in ('0074', '0084') else 'to'
        side_face = {'texture': '#side', 'uv': [0, 0, 16, 16]}
        web = {'from': [8 - half_width + inset, 8 - fill_radius, 8 - fill_radius],
               'to': [8 + half_width - inset, 8 + fill_radius, 8 + fill_radius],
               'faces': {'east': copy.deepcopy(side_face), 'west': copy.deepcopy(side_face)}}
        outer_sign = -1 if outer_corner == 'from' else 1
        rim_x = 8 + outer_sign * (half_width + inset)
        rim_radius = .60 * radius
        rim_face = 'west' if outer_sign < 0 else 'east'
        rim = {'from': [rim_x, 8 - rim_radius, 8 - rim_radius],
               'to': [rim_x, 8 + rim_radius, 8 + rim_radius],
               'faces': {rim_face: {'texture': '#rim', 'uv': [0, 0, 16, 16]}}}
        for hub_element in (hub, base['elements'][0], overlay['elements'][0]):
            for corner in ('from', 'to'):
                for axis in (1, 2):
                    hub_element[corner][axis] = 8 + (hub_element[corner][axis] - 8) * 1.12
        for model, hub_element in ((old, hub), (base, base['elements'][0])):
            model['elements'] = [hub_element, copy.deepcopy(web), copy.deepcopy(rim)] + copy.deepcopy(sectors)
            model['textures']['tread'] = 'vehicle:item/combina/cereale/t6'
            model['textures']['side'] = 'vehicle:item/combina/cereale/t7'
            model['textures']['rim'] = 'vehicle:item/combina/cereale/t8' if number in ('0074', '0079') else 'vehicle:item/combina/cereale/t9'
        for suffix, model in (('', old), ('_paint_base', base), ('_paint_overlay', overlay)):
            files[prefix + suffix + '.json'] = json.dumps(model, separators=(',', ':')).encode()
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(TARGET, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, data)
    manifest = json.loads((ASSETS / 'cl1000-cereale-manifest.json').read_text())
    for part in manifest['parts']:
        if part['item_model'][-4:] in WHEELS:
            part['element_count'] = 19
    MANIFEST.write_text(json.dumps(manifest, separators=(',', ':')) + '\n')
    print(f'Generated {TARGET}; 4 wheels, one display and 19 elements each')


if __name__ == '__main__':
    build()
