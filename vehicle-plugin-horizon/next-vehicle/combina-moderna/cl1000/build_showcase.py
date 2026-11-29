#!/usr/bin/env python3
"""Build a temporary, static 1.21.4 showcase of the approved CL1000.

Outputs a datapack plus the existing experimental asset pack inside a single
ZIP. Nothing is installed. Models, rotation, UV and orientation are unverified
in Minecraft; this is not a driveable machine or a production deployment.
"""
import argparse
import hashlib
import io
import json
import math
import re
import zipfile
from pathlib import Path


def quaternion(angles):
    x, y, z = (math.radians(float(v)) / 2 for v in angles)
    sx, cx, sy, cy, sz, cz = math.sin(x), math.cos(x), math.sin(y), math.cos(y), math.sin(z), math.cos(z)
    # Blockbench/Three XYZ Euler, equivalent to Rz * Ry * Rx.
    return (sx*cy*cz-cx*sy*sz, cx*sy*cz+sx*cy*sz, cx*cy*sz-sx*sy*cz, cx*cy*cz+sx*sy*sz)


def nums(seq):
    return ','.join(f'{float(x):.7f}f' for x in seq)


def zip_bytes(files):
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, (1980,1,1,0,0,0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
    return out.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parts_zip', type=Path)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.resolve() in (args.parts_zip.resolve(), args.manifest.resolve()):
        parser.error('Output must differ from input')
    data = json.loads(args.manifest.read_text())
    parts = data.get('parts', [])
    if data.get('format') != 1 or data.get('variant') != 'cereale' or len(parts) != 96:
        raise ValueError('Expected CL1000 cereale manifest with 96 pieces')
    pack = args.parts_zip.read_bytes()
    with zipfile.ZipFile(io.BytesIO(pack)) as z:
        if z.testzip() is not None or len(z.namelist()) != len(set(z.namelist())):
            raise ValueError('Invalid resource pack')
        if json.loads(z.read('pack.mcmeta'))['pack']['pack_format'] != 46:
            raise ValueError('Resource pack is not for 1.21.4')
        available = set(z.namelist())
    commands = ['# CL1000 static showcase, 96 ItemDisplays. Run clear before removing the datapack.']
    used = set()
    for p in parts:
        item = p['item_model']
        if not re.fullmatch(r'vehicle:combina_cereale_[0-9]{4}', item) or item in used:
            raise ValueError('Invalid item model in manifest')
        used.add(item)
        short = item.split(':',1)[1]
        if f'assets/vehicle/items/{short}.json' not in available or f'assets/vehicle/models/item/{short}.json' not in available:
            raise ValueError('Manifest and resource pack do not match: ' + item)
        pivot = p['pivot']; angles = p['rotation_degrees_xyz']; scale = float(p['display_scale'])
        if len(pivot) != 3 or len(angles) != 3 or any(not math.isfinite(float(v)) for v in pivot + angles) or scale != 8:
            raise ValueError('Invalid part transform')
        trans = nums([float(v)/16 for v in pivot]); left = nums(quaternion(angles)); size = nums([scale]*3)
        # Same 180-degree ItemDisplay compensation used by the Paper rigs.
        commands.append('summon minecraft:item_display ~ ~ ~ '
            + '{Tags:["horizon_cl1000_showcase"],Invulnerable:1b,item_display:"fixed",'
            + 'item:{id:"minecraft:leather_horse_armor",count:1,components:{"minecraft:item_model":"' + item
            + '","minecraft:dyed_color":16318462}},transformation:{translation:[' + trans
            + '],left_rotation:[' + left + '],scale:[' + size
            + '],right_rotation:[0.0f,1.0f,0.0f,0.0f]}}')
    function = '\n'.join(commands) + '\n'
    datapack = zip_bytes({
        'pack.mcmeta': json.dumps({'pack':{'pack_format':61,'description':'CL1000 static showcase - 1.21.4'}}).encode(),
        'data/horizon_cl1000/function/show.mcfunction': function.encode(),
        'data/horizon_cl1000/function/clear.mcfunction': b'kill @e[type=minecraft:item_display,tag=horizon_cl1000_showcase,distance=..32]\n',
    })
    instructions = '''CL1000 — PREZENTARE STATICA EXPERIMENTALA — MINECRAFT 1.21.4\n\nAcesta NU este vehiculul functional: nu se conduce, nu recolteaza si nu are scaun.\nModelul si texurile sunt convertite experimental; orientarea/UV nu sunt inca verificate in joc.\n\n1. Pune CL1000-resource-pack.zip in resourcepacks pentru fiecare jucator care priveste;\n   activeaza-l ca resource pack suplimentar. Nu inlocuieste pack-ul serverului.\n2. Pune CL1000-datapack.zip in <lume>/datapacks pe server (sau in lumea singleplayer).\n   Cu drepturi OP: /reload, apoi /datapack list ca sa verifici ca a fost incarcat.\n3. Intr-un spatiu liber pe sol, cu drepturi OP, executa: /function horizon_cl1000:show\n   Se creeaza 96 de ItemDisplay persistente, fara coliziune, la pozitia ta.\n   Nu repeta comanda daca nu vrei alte copii. Indeparteaza-te ca sa privesti modelul.\n4. Pentru eliminarea copiilor din raza de 32 blocuri: /function horizon_cl1000:clear\n   Ruleaza comanda din apropiere INAINTE de a scoate datapack-ul. Nu lasa afisajele pe server.\n\nPartile nu respecta protectiile de teren: arata modelul doar unde ai permisiune.\nResource pack-ul trebuie activat de fiecare privitor, altfel piesele pot fi invizibile sau gresite.\nDaca serverul impune propriul pack, compatibilitatea cu pack-ul local depinde de configuratia clientului.\nNu este pachet complet de server, nu modifica fisierele existente si nu este instalat automat.\n'''
    bundle = zip_bytes({'CL1000-resource-pack.zip':pack, 'CL1000-datapack.zip':datapack, 'CITESTE-MA.txt':instructions.encode()})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(bundle)
    print('Built static showcase:',args.output,'SHA-256',hashlib.sha256(bundle).hexdigest())

if __name__ == '__main__': main()
