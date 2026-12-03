#!/usr/bin/env python3
"""Structural regression checks for the user's separated CL1000 model."""
import copy, json, unittest, zipfile
from pathlib import Path
from reassemble_user_groups import build, piece_paths

ROOT=Path(__file__).resolve().parents[4]

class ReassembledUserModel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with zipfile.ZipFile(ROOT/'downloads/CL1000-Blockbench-original.zip') as z:
            cls.original=json.loads(z.read('CL1000-original.bbmodel'))
        cls.user=json.loads((ROOT/'downloads/CL1000-nou-pe-bucati.bbmodel').read_text())
        cls.generated,cls.mapping=build(cls.original,cls.user)

    def test_group_counts_and_restored_steering(self):
        self.assertEqual({'fata':124,'spate':184,'wheel1_20':17,'wheel2_38':17,
             'wheel3_75':17,'wheel4_93':17,'pipe_301':11,'rullo_481':49,
             'volan_restituit':17},self.mapping['groups'])
        self.assertEqual(17,self.mapping['recovered_steering_elements'])
        self.assertEqual(self.original['elements'],self.generated['elements'])
        self.assertEqual(self.original['textures'],self.generated['textures'])
        self.assertEqual(453,len(piece_paths(self.generated)))
        expected=json.loads((ROOT/'downloads/CL1000-reasamblat-pe-bucati.bbmodel').read_text())
        self.assertEqual(expected,self.generated)

    def test_changed_mesh_or_uv_is_rejected(self):
        edited=copy.deepcopy(self.user)
        vertices=edited['elements'][0]['vertices']
        next(iter(vertices.values()))[0]+=1
        with self.assertRaisesRegex(ValueError,'changed mesh or UV'):build(self.original,edited)

    def test_removed_nonsteering_piece_is_rejected(self):
        edited=copy.deepcopy(self.user)
        element=edited['elements'][0]['uuid']
        edited['elements']=[e for e in edited['elements'] if e['uuid']!=element]
        def prune(n):
            if isinstance(n,dict):
                n['children']=[x for x in n.get('children',[]) if x!=element]
                for child in n['children']:prune(child)
        for n in edited['outliner']:prune(n)
        with self.assertRaisesRegex(ValueError,'not in steering wheel'):build(self.original,edited)

if __name__=='__main__':unittest.main()
