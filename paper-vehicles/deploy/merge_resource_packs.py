#!/usr/bin/env python3
"""Merge the live Horizon vehicle pack with add-on packs.

The server serves ONE pack today (the HorizonOffRoader-*.zip referenced by
server.properties). BetterModel 2.x generates its own assets pack into
plugins/BetterModel/build.zip, which no client would ever receive, and the
vehicles-v2 display renderer ships its item models in a separate pack
(CI artifact vehicles-v2-pack). This tool builds a superset pack:

  * every entry of the CURRENT (live) pack is preserved byte-for-byte,
  * add-on entries are added under their own namespaces
    (assets/bettermodel/**, assets/bm_models/**, assets/horizonv2/**, ...),
  * the live pack's pack.mcmeta wins (pack_format untouched),
  * any path collision is a hard error, never a silent overwrite.

Usage: merge_resource_packs.py <current_pack.zip> <out.zip> [addon.zip ...]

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


def merge_all(current_bytes, addons):
    """addons: list of (label, bytes). Returns (merged_bytes, summary)."""
    current, cur_zf = _read_pack(current_bytes, 'Current')
    try:
        pack_format = json.loads(cur_zf.read('pack.mcmeta'))['pack']['pack_format']
    except Exception as exc:
        raise ValueError(f'Cannot read pack.mcmeta from current pack: {exc}')
    if not isinstance(pack_format, int):
        raise ValueError('pack.mcmeta pack_format is not an integer')

    merged = list(current)
    have = {i.filename for i, _ in current}
    summary = {'pack_format': pack_format, 'current_entries': len(current), 'addons': []}
    for label, addon_bytes in addons:
        entries, _ = _read_pack(addon_bytes, label)
        names = [i.filename for i, _ in entries]
        added = 0
        for info, data in entries:
            if info.filename == 'pack.mcmeta':
                continue  # keep the live pack's mcmeta
            if info.filename in have:
                raise ValueError('pack entry collision (%s): %s' % (label, info.filename))
            merged.append((info, data))
            have.add(info.filename)
            added += 1
        summary['addons'].append({'label': label, 'entries': len(entries), 'added': added})
    summary['total_entries'] = len(merged)

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
        for info, data in merged:
            zf.writestr(info.filename, data)
    return buf.getvalue(), summary


def merge(current_bytes, bettermodel_bytes):
    """Backward-compatible single-add-on merge."""
    bm_entries, _ = _read_pack(bettermodel_bytes, 'BetterModel')
    bm_names = [i.filename for i, _ in bm_entries]
    if not any('bettermodel' in n for n in bm_names):
        raise ValueError('BetterModel pack lacks bettermodel assets; refusing to merge')
    if not any('v2_sedan' in n for n in bm_names):
        raise ValueError('BetterModel pack lacks v2_sedan assets; model was not loaded')
    return merge_all(current_bytes, [('BetterModel', bettermodel_bytes)])


def main(argv):
    if len(argv) < 4:
        print(__doc__)
        raise SystemExit(2)
    current = pathlib_read(argv[1])
    out_path = argv[2]
    addons = [(Path_label(p), pathlib_read(p)) for p in argv[3:]]
    merged, summary = merge_all(current, addons)
    with open(out_path, 'wb') as fh:
        fh.write(merged)
    print(json.dumps(summary))


def Path_label(p):
    import os
    return os.path.basename(p)


def pathlib_read(path):
    with open(path, 'rb') as fh:
        return fh.read()


if __name__ == '__main__':
    main(sys.argv)
