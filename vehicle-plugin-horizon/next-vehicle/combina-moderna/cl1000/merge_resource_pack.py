#!/usr/bin/env python3
"""Add exported CL1000 parts to a verified *copy* of a 1.21.4 resource pack.

Does not install anything, modify the input packs, or create a Paper rig.
The caller must provide the SHA-256 of the exact base they intend to modify.
"""
import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

MODEL = re.compile(r'assets/vehicle/models/item/combina_cereale_[0-9]{4}(?:_paint_(?:base|overlay))?\.json\Z')
ITEM = re.compile(r'assets/vehicle/items/combina_cereale_[0-9]{4}(?:_paint)?\.json\Z')
TEXTURE = re.compile(r'assets/vehicle/textures/item/combina/cereale/t[0-9]+\.png\Z')


def read_zip(path):
    with zipfile.ZipFile(path) as archive:
        infos = archive.infolist()
        names = [i.filename for i in infos]
        if len(names) != len(set(names)):
            raise ValueError('Duplicate ZIP entries: ' + str(path))
        if any(n.startswith('/') or '\\' in n or '..' in n.split('/') for n in names):
            raise ValueError('Unsafe ZIP path: ' + str(path))
        bad = archive.testzip()
        if bad:
            raise ValueError('Corrupted ZIP entry: ' + bad)
        return {i.filename: archive.read(i) for i in infos if not i.is_dir()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('parts', type=Path)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--base-sha256', required=True, help='SHA-256 of the base pack (64 hex characters)')
    args = parser.parse_args()
    if not re.fullmatch(r'[a-fA-F0-9]{64}', args.base_sha256):
        parser.error('Expected a full SHA-256 of the base pack')
    if args.output.resolve() in (args.base.resolve(), args.parts.resolve(), args.manifest.resolve()):
        parser.error('Output must differ from every input')
    if args.output.exists():
        parser.error('Output exists; choose a new path')
    digest = hashlib.sha256(args.base.read_bytes()).hexdigest()
    if digest != args.base_sha256.lower():
        raise ValueError('Base SHA-256 mismatch; no output written')
    base, additions = read_zip(args.base), read_zip(args.parts)
    if json.loads(base['pack.mcmeta'])['pack']['pack_format'] != 46:
        raise ValueError('Base pack must have pack_format 46 (Minecraft 1.21.4)')
    if json.loads(additions.pop('pack.mcmeta'))['pack']['pack_format'] != 46:
        raise ValueError('Invalid parts pack format')
    if not additions or any(not (MODEL.fullmatch(n) or ITEM.fullmatch(n) or TEXTURE.fullmatch(n)) for n in additions):
        raise ValueError('Parts ZIP contains an unexpected entry')
    collisions = base.keys() & additions.keys()
    if collisions:
        raise ValueError('Existing pack assets would be overwritten: ' + ', '.join(sorted(collisions)))
    manifest = json.loads(args.manifest.read_text())
    if manifest.get('format') != 1 or manifest.get('variant') != 'cereale':
        raise ValueError('Invalid parts manifest')
    parts = manifest.get('parts', [])
    names = [p['item_model'] for p in parts]
    if not names or len(names) != len(set(names)) or any(not re.fullmatch(r'vehicle:combina_cereale_[0-9]{4}', n) for n in names):
        raise ValueError('Invalid or duplicated item models in manifest')
    expected = set()
    def textures(model):
        for ref in model.get('textures', {}).values():
            if not re.fullmatch(r'vehicle:item/combina/cereale/t[0-9]+', ref):
                raise ValueError('Unexpected texture reference: ' + ref)
            texture_path = 'assets/vehicle/textures/' + ref.split(':', 1)[1] + '.png'
            expected.add(texture_path)
            if not additions[texture_path].startswith(b'\x89PNG\r\n\x1a\n'):
                raise ValueError('Invalid texture: ' + texture_path)
    for name in names:
        item = name.split(':', 1)[1]
        model_path, item_path = f'assets/vehicle/models/item/{item}.json', f'assets/vehicle/items/{item}.json'
        expected.update((model_path, item_path))
        model, definition = json.loads(additions[model_path]), json.loads(additions[item_path])
        if definition.get('model') != {'type': 'minecraft:model', 'model': 'vehicle:item/' + item}:
            raise ValueError('Item definition mismatch: ' + item)
        textures(model)
        # Paint models are separate item definitions; unpainted assets stay byte-identical.
        paint_item = f'assets/vehicle/items/{item}_paint.json'
        expected.add(paint_item)
        paint_def = json.loads(additions[paint_item]).get('model', {})
        if paint_def.get('type') != 'minecraft:composite': raise ValueError('Invalid paint composite: '+item)
        layers = paint_def.get('models', [])
        valid_base = {'type':'minecraft:model', 'model':f'vehicle:item/{item}_paint_base',
                      'tints':[{'type':'minecraft:dye', 'default':16777215}]}
        valid_overlay = {'type':'minecraft:model', 'model':f'vehicle:item/{item}_paint_overlay',
                         'tints':[{'type':'minecraft:dye', 'default':16777215}]}
        if layers not in ([valid_base], [valid_base, valid_overlay]): raise ValueError('Invalid paint layers: '+item)
        for layer in layers:
            path = 'assets/vehicle/models/' + layer['model'].split(':', 1)[1] + '.json'
            expected.add(path)
            textures(json.loads(additions[path]))
    if set(additions) != expected:
        raise ValueError('Parts ZIP and manifest do not describe the same assets')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation prevents accidental overwrites, including a concurrent one.
    try:
        with args.output.open('xb') as output, zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as archive:
            for name, data in sorted((base | additions).items()):
                info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(info, data)
    except Exception:
        # Remove only a partial file we successfully created, never an existing file.
        if 'output' in locals() and not output.closed:
            output.close()
        if 'output' in locals():
            args.output.unlink(missing_ok=True)
        raise
    print('Added', len(parts), 'CL1000 item models; output SHA-256:', hashlib.sha256(args.output.read_bytes()).hexdigest())
    print('Experimental pack only: no deployment, rig, or Minecraft validation.')


if __name__ == '__main__':
    main()
