#!/usr/bin/env python3
"""Unit tests for the offline resource-pack merge tool."""
import io
import json
import sys
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'deploy'))
import merge_resource_packs


def make_pack(pack_format, entries):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
        zf.writestr('pack.mcmeta', json.dumps({'pack': {'pack_format': pack_format, 'description': 'test'}}))
        for name, data in entries.items():
            zf.writestr(name, data)
    return buf.getvalue()


CURRENT_JSON = b'{"model":"horizonvehicles:item/off_roader_body_part_00"}'
CURRENT = make_pack(46, {'assets/horizonvehicles/items/off_roader_body_part_00.json': CURRENT_JSON})


def make_overlay_pack(pack_format, overlay_directory, overlay_entries, assets):
    buf = io.BytesIO()
    mcmeta = {'pack': {'pack_format': pack_format, 'description': 'addon'},
              'overlays': {'entries': [{'formats': [pack_format, 75], 'directory': overlay_directory,
                                        'min_format': pack_format, 'max_format': 75}]}}
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
        zf.writestr('pack.mcmeta', json.dumps(mcmeta))
        for rel in overlay_entries:
            zf.writestr(overlay_directory + '/' + rel, b'overlay-bytes')
        for name, data in assets.items():
            zf.writestr(name, data)
    return buf.getvalue()
BETTERMODEL = make_pack(46, {'assets/bettermodel/models/item/v2_sedan.json': b'{"parent":"minecraft:item/generated"}',
                             'assets/bm_models/items/v2_sedan.json': b'{"model":{"type":"minecraft:model","model":"bettermodel:item/v2_sedan"}}',
                             'assets/bettermodel/textures/entity/v2_sedan.png': b'\x89PNG-fake'})


class MergeTests(unittest.TestCase):
    def test_merge_unions_entries_and_keeps_current_mcmeta(self):
        merged, summary = merge_resource_packs.merge(CURRENT, BETTERMODEL)
        with zipfile.ZipFile(io.BytesIO(merged)) as zf:
            names = set(zf.namelist())
            self.assertIn('assets/horizonvehicles/items/off_roader_body_part_00.json', names)
            self.assertIn('assets/bettermodel/models/item/v2_sedan.json', names)
            self.assertIn('assets/bm_models/items/v2_sedan.json', names)
            meta = json.loads(zf.read('pack.mcmeta'))
            self.assertEqual(meta['pack']['pack_format'], 46)
        self.assertEqual(summary['current_entries'], 2)   # mcmeta + 1 asset
        self.assertEqual(summary['total_entries'], 5)
        self.assertEqual(summary['pack_format'], 46)
        self.assertEqual(summary['addons'][0]['added'], 3)

    def test_current_pack_keeps_bettermodel_mcmeta_out(self):
        bm = make_pack(63, {'assets/bettermodel/models/item/v2_sedan.json': b'{}'})
        merged, summary = merge_resource_packs.merge(CURRENT, bm)
        with zipfile.ZipFile(io.BytesIO(merged)) as zf:
            self.assertEqual(json.loads(zf.read('pack.mcmeta'))['pack']['pack_format'], 46)

    def test_collision_is_rejected(self):
        bm = make_pack(46, {'assets/horizonvehicles/items/off_roader_body_part_00.json': b'tampered',
                            'assets/bettermodel/models/item/v2_sedan.json': b'{}'})
        with self.assertRaisesRegex(ValueError, 'collision'):
            merge_resource_packs.merge(CURRENT, bm)

    def test_missing_bettermodel_assets_rejected(self):
        bm = make_pack(46, {'assets/otherpack/models/item/unrelated.json': b'{}'})
        with self.assertRaisesRegex(ValueError, 'BetterModel'):
            merge_resource_packs.merge(CURRENT, bm)

    def test_identical_bytes_are_skipped_idempotently(self):
        same = make_pack(46, {'assets/horizonvehicles/items/off_roader_body_part_00.json':
                              CURRENT_JSON,
                              'assets/bettermodel/models/item/x.json': b'{}'})
        merged, summary = merge_resource_packs.merge_all(CURRENT, [('bettermodel', same)])
        self.assertEqual(summary['addons'][0]['kept'], 1)
        self.assertEqual(summary['addons'][0]['added'], 1)
        self.assertEqual(summary['total_entries'], 3)

    def test_merge_all_with_v2_addon(self):
        v2 = make_pack(46, {'assets/horizonv2/items/v2_sedan_body.json': b'{"model":"horizonv2:item/v2_sedan_body"}',
                            'assets/horizonv2/textures/item/v2_sedan_atlas.png': b'\x89PNG-fake-atlas'})
        merged, summary = merge_resource_packs.merge_all(CURRENT, [('bettermodel', BETTERMODEL), ('vehicles-v2', v2)])
        with zipfile.ZipFile(io.BytesIO(merged)) as zf:
            names = set(zf.namelist())
            self.assertIn('assets/horizonvehicles/items/off_roader_body_part_00.json', names)
            self.assertIn('assets/bettermodel/models/item/v2_sedan.json', names)
            self.assertIn('assets/horizonv2/items/v2_sedan_body.json', names)
            self.assertEqual(json.loads(zf.read('pack.mcmeta'))['pack']['pack_format'], 46)
        self.assertEqual(summary['total_entries'], 2 + 3 + 2)
        self.assertEqual([a['label'] for a in summary['addons']], ['bettermodel', 'vehicles-v2'])

    def test_addon_refresh_roots_replace_previous_deploy_bytes(self):
        first_v2 = make_pack(46, {'assets/horizonv2/models/item/v2_sedan_body.json': b'{"v":1}'})
        once, _ = merge_resource_packs.merge_all(CURRENT, [('vehicles-v2', first_v2, ('assets/horizonv2/',))])
        redesigned = make_pack(46, {'assets/horizonv2/models/item/v2_sedan_body.json': b'{"v":2}'})
        merged, summary = merge_resource_packs.merge_all(once, [('vehicles-v2', redesigned, ('assets/horizonv2/',))])
        with zipfile.ZipFile(io.BytesIO(merged)) as zf:
            self.assertEqual(zf.read('assets/horizonv2/models/item/v2_sedan_body.json'), b'{"v":2}')
        self.assertEqual(summary['addons'][0]['overridden'], 1)
        self.assertEqual(summary['addons'][0]['added'], 0)

    def test_refresh_roots_do_not_touch_the_user_pack(self):
        first_v2 = make_pack(46, {'assets/horizonv2/models/item/v2_sedan_body.json': b'{"v":1}'})
        once, _ = merge_resource_packs.merge_all(CURRENT, [('vehicles-v2', first_v2, ('assets/horizonv2/',))])
        # a tampered entry OUTSIDE the refresh root must still be a hard error
        tampered = make_pack(46, {'assets/horizonvehicles/items/off_roader_body_part_00.json': b'tampered'})
        with self.assertRaisesRegex(ValueError, 'collision'):
            merge_resource_packs.merge_all(once, [('vehicles-v2', tampered, ('assets/horizonv2/',))])

    def test_conflict_outside_refresh_roots_still_rejected(self):
        bm = make_pack(46, {'assets/horizonvehicles/items/off_roader_body_part_00.json': b'tampered'})
        with self.assertRaisesRegex(ValueError, 'collision'):
            merge_resource_packs.merge_all(CURRENT, [('BetterModel', bm,
                                                      ('bettermodel_legacy/', 'bettermodel_modern/',
                                                       'assets/bettermodel/', 'assets/bm_models/'))])

    def test_two_addon_spec_stays_strict(self):
        first_v2 = make_pack(46, {'assets/horizonv2/models/item/v2_sedan_body.json': b'{"v":1}'})
        once, _ = merge_resource_packs.merge_all(CURRENT, [('vehicles-v2', first_v2)])
        redesigned = make_pack(46, {'assets/horizonv2/models/item/v2_sedan_body.json': b'{"v":2}'})
        with self.assertRaisesRegex(ValueError, 'collision'):
            merge_resource_packs.merge_all(once, [('vehicles-v2', redesigned)])

    def test_merge_all_collision_between_addons_rejected(self):
        bm = make_pack(46, {'assets/bettermodel/models/item/v2_sedan.json': b'{}'})
        v2 = make_pack(46, {'assets/bettermodel/models/item/v2_sedan.json': b'duplicate'})
        with self.assertRaisesRegex(ValueError, 'collision'):
            merge_resource_packs.merge_all(CURRENT, [('bettermodel', bm), ('vehicles-v2', v2)])


if __name__ == '__main__':
    unittest.main()


class OverlayMergeTests(unittest.TestCase):
    def test_overlay_declaration_is_carried_into_merged_mcmeta(self):
        addon = make_overlay_pack(63, 'test_addon_overlay',
                                  ['assets/testpack/models/x.json'],
                                  {'assets/testpack/root_only.png': b'root'})
        merged, summary = merge_resource_packs.merge_all(CURRENT, [('addon', addon)])
        with zipfile.ZipFile(io.BytesIO(merged)) as zf:
            meta = json.loads(zf.read('pack.mcmeta'))
            names = set(zf.namelist())
        self.assertEqual(meta['pack']['pack_format'], 46)  # live format wins
        dirs = [e['directory'] for e in meta['overlays']['entries']]
        self.assertEqual(dirs, ['test_addon_overlay'])
        self.assertIn('test_addon_overlay/assets/testpack/models/x.json', names)
        self.assertIn('assets/testpack/root_only.png', names)

    def test_overlay_without_entries_is_rejected(self):
        buf = io.BytesIO()
        mcmeta = {'pack': {'pack_format': 63},
                  'overlays': {'entries': [{'formats': [46, 75], 'directory': 'ghost_overlay'}]}}
        with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.writestr('pack.mcmeta', json.dumps(mcmeta))
            zf.writestr('assets/testpack/x.png', b'root')
        with self.assertRaisesRegex(ValueError, 'overlay'):
            merge_resource_packs.merge_all(CURRENT, [('addon', buf.getvalue())])

    def test_overlay_shadowing_reserved_root_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'reserved root'):
            make_addon = make_overlay_pack(63, 'assets', ['testpack/x.json'], {})
            merge_resource_packs.merge_all(CURRENT, [('addon', make_addon)])

    def test_same_overlay_redeclared_on_redeploy_is_idempotent(self):
        addon = make_overlay_pack(63, 'test_addon_overlay',
                                  ['assets/testpack/models/x.json'],
                                  {'assets/testpack/root_only.png': b'root'})
        once, _ = merge_resource_packs.merge_all(CURRENT, [('addon', addon)])
        twice, summary = merge_resource_packs.merge_all(once, [('addon', addon)])
        with zipfile.ZipFile(io.BytesIO(twice)) as zf:
            meta = json.loads(zf.read('pack.mcmeta'))
        dirs = [e['directory'] for e in meta['overlays']['entries']]
        self.assertEqual(dirs, ['test_addon_overlay'])
        self.assertEqual(summary['addons'][0]['kept'], 2)

    def test_conflicting_bytes_on_redeploy_still_rejected(self):
        addon = make_overlay_pack(63, 'test_addon_overlay',
                                  ['assets/testpack/models/x.json'],
                                  {'assets/testpack/root_only.png': b'root'})
        once, _ = merge_resource_packs.merge_all(CURRENT, [('addon', addon)])
        tampered = make_overlay_pack(63, 'test_addon_overlay',
                                     ['assets/testpack/models/x.json'],
                                     {'assets/testpack/root_only.png': b'TAMPERED'})
        with self.assertRaisesRegex(ValueError, 'collision'):
            merge_resource_packs.merge_all(once, [('addon', tampered)])


class PackPngTests(unittest.TestCase):
    def test_addon_pack_png_is_dropped_when_live_has_one(self):
        live = make_pack(46, {'assets/horizonvehicles/items/off_roader_body_part_00.json': CURRENT_JSON,
                              'pack.png': b'live-icon'})
        addon = make_pack(63, {'assets/bettermodel/x.json': b'{}', 'pack.png': b'addon-icon'})
        merged, summary = merge_resource_packs.merge_all(live, [('addon', addon)])
        with zipfile.ZipFile(io.BytesIO(merged)) as zf:
            self.assertEqual(zf.read('pack.png'), b'live-icon')
        self.assertEqual(summary['addons'][0]['kept'], 1)
        self.assertEqual(summary['addons'][0]['added'], 1)

    def test_addon_pack_png_used_when_live_has_none(self):
        addon = make_pack(63, {'assets/bettermodel/x.json': b'{}', 'pack.png': b'addon-icon'})
        merged, summary = merge_resource_packs.merge_all(CURRENT, [('addon', addon)])
        with zipfile.ZipFile(io.BytesIO(merged)) as zf:
            self.assertEqual(zf.read('pack.png'), b'addon-icon')
