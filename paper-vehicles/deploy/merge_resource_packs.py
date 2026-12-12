#!/usr/bin/env python3
"""Merge the live Horizon vehicle pack with add-on packs.

The server serves ONE pack today (the HorizonOffRoader-*.zip referenced by
server.properties). BetterModel 2.x generates its own pack into
plugins/BetterModel/build.zip (pack_format 46, optional overlay directories
such as bettermodel_modern/ and bettermodel_legacy/ next to the root
assets/, with the overlays declared in the addon's pack.mcmeta). The
vehicles-v2 display renderer ships its item models in a separate pack
(CI artifact vehicles-v2-pack). This tool builds a superset pack:

  * every entry of the CURRENT (live) pack is preserved byte-for-byte
    (the only rewritten file is pack.mcmeta, see below),
  * add-on entries are added under their own namespaces and overlay
    directories,
  * the live pack's pack.mcmeta wins for all pack/format settings; overlay
    declarations from add-on pack.mcmetas are carried over into the merged
    pack.mcmeta (vanilla only applies overlays that are declared),
    duplicate overlay directory declarations are skipped, and overlay
    directories that reference no merged entries are rejected,
  * an identical path with identical bytes is skipped (idempotent
    re-deploys); an identical path with different bytes is a hard error,
    never a silent overwrite, except pack.png (a cosmetic icon: the live
    pack's own icon always wins) and except add-on-owned refresh roots
    (see below).

Each add-on may declare `refresh_roots`, a tuple of path prefixes the
add-on itself owns (e.g. our vehicles-v2 add-on owns assets/horizonv2/,
BetterModel owns bettermodel_*/ and assets/bettermodel|bm_models/). On a
re-deploy the add-on's bytes may replace a live entry under those roots —
those entries came from our own previous deploy, not from the user's pack.
Everywhere else a byte conflict stays a hard error, so the user's pack is
never silently overwritten.

Usage: merge_resource_packs.py <current_pack.zip> <out.zip> [addon.zip ...]

Prints a one-line JSON summary. Offline tool; no server access.
"""
import hashlib
import io
import json
import re
import sys
import zipfile

ADDON_REFRESH_ROOTS = ('assets/horizonv2/', 'bettermodel_legacy/', 'bettermodel_modern/',
                       'assets/bettermodel/', 'assets/bm_models/')
"""Path prefixes our own add-ons ship (vehicles-v2, BetterModel). Only add-on
entries under these roots may ever be refreshed on re-deploy; everything else
in the live pack byte-compared strict. The add-on packs never ship paths
outside these prefixes, so widening past what they ship has no effect."""
RESERVED_ROOTS = {'assets', 'data', 'pack.mcmeta', 'pack.png', 'resourcepacks'}
OVERLAY_DIR = re.compile(r'[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+)*')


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


def _mcmeta(entries_by_name, label, required):
    raw = entries_by_name.get('pack.mcmeta')
    if raw is None:
        if required:
            raise ValueError(f'Cannot read pack.mcmeta from {label} pack: missing')
        return None
    try:
        meta = json.loads(raw)
    except Exception as exc:
        raise ValueError(f'{label} pack.mcmeta is not valid JSON: {exc}')
    if not isinstance(meta, dict) or not isinstance(meta.get('pack'), dict):
        raise ValueError(f'{label} pack.mcmeta lacks a pack section')
    return meta


def _overlay_entries(meta, label):
    if not meta:
        return []
    overlays = meta.get('overlays')
    if not overlays:
        return []
    if not isinstance(overlays, dict) or not isinstance(overlays.get('entries'), list):
        raise ValueError(f'{label} pack.mcmeta has a malformed overlays section')
    out = []
    for e in overlays['entries']:
        if not isinstance(e, dict):
            raise ValueError(f'{label} overlay entry is not an object')
        directory = e.get('directory')
        if not isinstance(directory, str) or not directory:
            raise ValueError(f'{label} overlay entry lacks a directory')
        if OVERLAY_DIR.fullmatch(directory) is None:
            raise ValueError(f'{label} overlay directory is unsafe: {directory!r}')
        if directory.split('/')[0] in RESERVED_ROOTS:
            raise ValueError(f'{label} overlay directory shadows a reserved root: {directory!r}')
        out.append(e)
    return out


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def merge_all(current_bytes, addons):
    """addons: list of (label, bytes). Returns (merged_bytes, summary)."""
    current, cur_zf = _read_pack(current_bytes, 'Current')
    current_map = {i.filename: d for i, d in current}
    cur_meta = _mcmeta(current_map, 'Current', required=True)
    pack_format = cur_meta['pack'].get('pack_format')
    if not isinstance(pack_format, int):
        raise ValueError('pack.mcmeta pack_format is not an integer')

    merged = list(current)
    have = set(current_map)
    have_sha = {name: _sha(d) for name, d in current_map.items()}
    overlays = list(_overlay_entries(cur_meta, 'Current'))
    overlay_dirs = {e['directory'] for e in overlays}

    def overlay_backed(directory, names):
        prefix = directory + '/'
        return any(n.startswith(prefix) or n == directory for n in names)

    for directory in overlay_dirs:
        if not overlay_backed(directory, have):
            raise ValueError('Current pack overlay %r references no entries in the pack' % directory)

    summary = {'pack_format': pack_format, 'current_entries': len(current), 'addons': []}
    for addon_spec in addons:
        if len(addon_spec) == 2:
            label, addon_bytes = addon_spec
            refresh_roots = ()
        elif len(addon_spec) == 3:
            label, addon_bytes, refresh_roots = addon_spec
            refresh_roots = tuple(refresh_roots)
        else:
            raise ValueError('add-on spec must be (label, bytes) or (label, bytes, refresh_roots)')
        entries, _ = _read_pack(addon_bytes, label)
        addon_map = {i.filename: d for i, d in entries}
        addon_meta = _mcmeta(addon_map, label, required=False)
        added = kept = overridden = 0
        for info, data in entries:
            if info.filename == 'pack.mcmeta':
                continue  # declarations are carried over, bytes are not
            if info.filename == 'pack.png' and 'pack.png' in have:
                kept += 1  # cosmetic icon: the live pack keeps its own
                continue
            if info.filename in have:
                if have_sha[info.filename] == _sha(data):
                    kept += 1
                    continue
                if refresh_roots and info.filename.startswith(refresh_roots):
                    for idx, (inf, _d) in enumerate(merged):
                        if inf.filename == info.filename:
                            merged[idx] = (info, data)
                            break
                    have_sha[info.filename] = _sha(data)
                    overridden += 1
                    continue
                raise ValueError('pack entry collision (%s): %s' % (label, info.filename))
            merged.append((info, data))
            have.add(info.filename)
            have_sha[info.filename] = _sha(data)
            added += 1
        for e in _overlay_entries(addon_meta, label):
            directory = e['directory']
            if directory in overlay_dirs:
                continue  # same overlay re-declared (idempotent re-deploy)
            if not overlay_backed(directory, have):
                raise ValueError('%s overlay %r references no entries in the merged pack' % (label, directory))
            overlays.append(e)
            overlay_dirs.add(directory)
        summary['addons'].append({'label': label, 'entries': len(entries),
                                  'added': added, 'kept': kept, 'overridden': overridden})
    summary['total_entries'] = len(merged)

    final_meta = json.loads(json.dumps(cur_meta))
    if overlays:
        final_meta['overlays'] = {'entries': overlays}
    final_mcmeta = json.dumps(final_meta, separators=(',', ':')).encode('utf-8')

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
        for info, data in merged:
            if info.filename == 'pack.mcmeta':
                zf.writestr('pack.mcmeta', final_mcmeta)
            else:
                zf.writestr(info.filename, data)
    return buf.getvalue(), summary


def merge(current_bytes, bettermodel_bytes):
    """Backward-compatible single-add-on merge (structural check only)."""
    bm_entries, _ = _read_pack(bettermodel_bytes, 'BetterModel')
    bm_names = [i.filename for i, _ in bm_entries]
    # BetterModel obfuscates model/texture names, so no content-name check is
    # possible; verify the pack instead carries bettermodel assets/overlays.
    if not any(n.startswith(('bettermodel_modern/', 'bettermodel_legacy/', 'assets/bettermodel/', 'assets/bm_models/'))
               for n in bm_names):
        raise ValueError('BetterModel pack lacks BetterModel assets; refusing to merge')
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
