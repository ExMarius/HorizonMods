#!/usr/bin/env python3
"""Prove the reassembled user's model produces the currently tracked game assets.

Run with a Python containing numpy and scipy; no server resources are edited.
"""
import json, subprocess, sys, tempfile, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
CL=ROOT/'vehicle-plugin-horizon/next-vehicle/combina-moderna/cl1000'
MINECRAFT=CL.parent/'minecraft'

def run(*args):subprocess.run([sys.executable,*map(str,args)],cwd=ROOT,check=True)

def main():
    with tempfile.TemporaryDirectory(prefix='cl1000-export-') as t:
        t=Path(t);cubes=t/'cuburi.bbmodel';flat=t/'piese.bbmodel';pack=t/'piese.zip';manifest=t/'manifest.json';java=t/'Cl1000Parts.java'
        run(CL/'convert_bbmodel.py',ROOT/'downloads/CL1000-reasamblat-pe-bucati.bbmodel',cubes)
        run(CL/'flatten_parts.py',cubes,flat)
        # The user regrouped elements, so restore the approved original order
        # for stable model IDs and identical bytes, not for geometric changes.
        with zipfile.ZipFile(ROOT/'downloads/CL1000-Blockbench-original.zip') as z:original=json.loads(z.read('CL1000-original.bbmodel'))
        order=[]
        def visit(node):
            if isinstance(node,str):order.append(node)
            else:
                for child in node['children']:visit(child)
        for node in original['outliner']:visit(node)
        if len(set(order))!=453:raise ValueError('Original traversal changed')
        rank={eid:i for i,eid in enumerate(order)}
        data=json.loads(flat.read_text());data['elements'].sort(key=lambda e:rank[e['uuid']])
        def sort_node(node):
            node['children'].sort(key=lambda child:rank[child] if isinstance(child,str) else 99999)
            for child in node['children']:
                if isinstance(child,dict):sort_node(child)
        for node in data['outliner']:sort_node(node)
        flat.write_text(json.dumps(data,separators=(',',':'))+'\n')
        run(MINECRAFT/'build_parts.py',flat,'--variant','cereale','--compact-wheels','--output',pack,'--manifest',manifest)
        run(CL/'generate_paper_parts.py',manifest,java)
        tracked=CL/'assets/backup-81/cl1000-cereale-parts.zip'
        tracked_java=t/'backup-java.java'
        run(CL/'generate_paper_parts.py', CL/'assets/backup-81/cl1000-cereale-manifest.json', tracked_java)
        if pack.read_bytes()!=tracked.read_bytes():raise ValueError('Generated pack is not byte-identical to 81-display backup pack')
        if java.read_bytes()!=tracked_java.read_bytes():raise ValueError('Generated rig metadata differs')
        print('PASS: user reassembly produces the exact same pack and rig as the 81-display backup.')
if __name__=='__main__':main()
