#!/usr/bin/env python3
"""Generate exact part metadata from the candidate export (not installation)."""
import argparse
from pathlib import Path
from build_candidate import build
HERE=Path(__file__).resolve().parent
DEFAULT=HERE.parents[2]/'paper-plugin/src/main/java/com/mrcrayfish/vehicle/paper/render/SeederParts.java'
def generate():
 _,m=build(HERE/'semanatoare-horizon.bbmodel')
 def number(n):return f'{float(n):.8f}F'
 out=['package com.mrcrayfish.vehicle.paper.render;','','import java.util.List;','','/** Generated from the seeder candidate. Not evidence of client correctness. */','final class SeederParts {','    private SeederParts() {}','    static final float DISPLAY_SCALE = 8.0F;','    record Part(String item, String bone, float x, float y, float z, float rx, float ry, float rz) {}','    static final List<Part> PARTS = List.of(']
 for p in m['parts']:
  item=p['item_model'].split(':',1)[1];vals=','.join(number(n) for n in list(p['pivot'])+list(p['rotation_degrees_xyz']))
  out.append(f'        new Part("{item}","{p["bone"]}",{vals}),')
 out[-1]=out[-1].rstrip(',');out.extend(['    );','}']);return '\n'.join(out)+'\n'
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');ap.add_argument('--output',type=Path,default=DEFAULT);a=ap.parse_args();content=generate()
 if a.check:
  if not a.output.exists() or a.output.read_text()!=content:raise SystemExit('Metadata is stale')
 else:a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(content)
 print('Seeder metadata:',len(build(HERE/'semanatoare-horizon.bbmodel')[1]['parts']),'parts')
if __name__=='__main__':main()
