#!/usr/bin/env python3
"""Merge the live Horizon vehicle pack with the BetterModel-generated pack.

The server serves ONE pack today (the HorizonOffRoader-*.zip referenced by
server.properties). BetterModel 2.x generates its own assets pack into
plugins/BetterModel/build.zip, which no client would ever receive. This tool
builds a superset pack:

  * every entry of the CURRENT pack is preserved byte-for-byte,
  * BetterModel entries are added under their own namespaces
    (assets/bettermodel/**, assets/bm_models/**, bm item definitions),
  * the current pack.mcmeta wins (pack_format untouched),
  * any path collision is a hard error, never a silent overwrite.

Usage: merge_resource_packs.py <current_pack.zip> <bettermodel_build.zip> <out.zip>

Prints a one-line JSON summary. Offline tool; no server access.
"""
import io
import json
import sys
import zipfile


def _read_pack(data, label):
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as exc:
        raise ValueError(f'{label} pack is not a zip: {exc}')
    bad = zf.testzip()
    if bad is not None:
        raise ValueError(f'{label} pack entry corrupt: {bad}')
    infos = zf.infolist()
    names = [i.filename for i in infos]
    if len(names) != len(set(names)):
        raise ValueError(f'{label} pack contains duplicate entries')
    entries = [(i, zf.read(i.filename)) for i in infos]
    return entries, zf


def merge(current_bytes, bettermodel_bytes):
    current, cur_zf = _read_pack(current_bytes, 'Current')
    bettermodel, bm_zf = _read_pack(bettermodel_bytes, 'BetterModel')
    bm_names = [i.filename for i, _ in bettermodel]
    if not any('bettermodel' in n for n in bm_names):
        raise ValueError('BetterModel pack lacks bettermodel assets; refusing to merge')
    if not any('v2_sedan' in n for n in bm_names):
        raise ValueError('BetterModel pack lacks v2_sedan assets; model was not loaded')
    try:
        pack_format = json.loads(cur_zf.read('pack.mcmeta'))['pack']['pack_format']
    except Exception as exc:
        raise ValueError(f'Cannot read pack.mcmeta from current pack: {exc}')
    if not isinstance(pack_format, int):
        raise ValueError('pack.mcmeta pack_format is not an integer')

    merged = list(current)
    have = {i.filename for i, _ in current}
    added = 0
    for info, data in bettermodel:
        if info.filename == 'pack.mcmeta':
            continue  # keep the current (known-good for the served Minecraft version)
        if info.filename in have:
            raise ValueError('pack entry collision: ' + info.filename)
        merged.append((info, data))
        have.add(info.filename)
        added += 1

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
        for info, data in merged:
            zf.writestr(info.filename, data)
    summary = {
        'pack_format': pack_format,
        'current_entries': len(current),
        'bettermodel_added': added,
        'total_entries': len(merged),
    }
    return buf.getvalue(), summary


def main(argv):
    if len(argv) != 4:
        print(__doc__)
        raise SystemExit(2)
    current = pathlib_read(argv[1])
    bettermodel = pathlib_read(argv[2])
    merged, summary = merge(current, bettermodel)
    with open(argv[3], 'wb') as fh:
        fh.write(merged)
    print(json.dumps(summary))


def pathlib_read(path):
    with open(path, 'rb') as fh:
        return fh.read()


if __name__ == '__main__':
    main(sys.argv)
