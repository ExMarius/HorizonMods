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


CURRENT = make_pack(46, {'assets/horizonvehicles/items/off_roader_body_part_00.json': b'{"model":"horizonvehicles:item/off_roader_body_part_00"}'})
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
        bm = make_pack(46, {'assets/bettermodel/models/item/unrelated.json': b'{}'})
        with self.assertRaisesRegex(ValueError, 'v2_sedan'):
            merge_resource_packs.merge(CURRENT, bm)

    def test_missing_v2_sedan_rejected(self):
        bm = make_pack(46, {'assets/bm_models/items/something_else.json': b'{}'})
        with self.assertRaisesRegex(ValueError, 'bettermodel|v2_sedan'):
            merge_resource_packs.merge(CURRENT, bm)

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

    def test_merge_all_collision_between_addons_rejected(self):
        bm = make_pack(46, {'assets/bettermodel/models/item/v2_sedan.json': b'{}'})
        v2 = make_pack(46, {'assets/bettermodel/models/item/v2_sedan.json': b'duplicate'})
        with self.assertRaisesRegex(ValueError, 'collision'):
            merge_resource_packs.merge_all(CURRENT, [('bettermodel', bm), ('vehicles-v2', v2)])


if __name__ == '__main__':
    unittest.main()
