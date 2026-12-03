#!/usr/bin/env python3
"""Generate rig metadata for the realistic five-display candidate."""
import argparse
from pathlib import Path
from build_candidate import build
HERE=Path(__file__).resolve().parent
DEFAULT=HERE.parents[2]/'paper-plugin/src/main/java/com/mrcrayfish/vehicle/paper/render/SeederParts.java'
def generate():
 _,m=build()
 def num(n):return f'{float(n):.8f}F'
 lines=['package com.mrcrayfish.vehicle.paper.render;','','import java.util.List;','','/** Generated from the realistic seeder candidate; client testing is required. */','final class SeederParts {','    private SeederParts() {}','    static final float DISPLAY_SCALE = 8.0F;','    record Part(String item, String bone, float x, float y, float z, float rx, float ry, float rz) {}','    static final List<Part> PARTS = List.of(']
 for part in m['parts']:
  vals=','.join(num(n) for n in list(part['pivot'])+list(part['rotation_degrees_xyz']));name=part['item_model'].split(':',1)[1]
  lines.append(f'        new Part("{name}","{part["bone"]}",{vals}),')
 lines[-1]=lines[-1].rstrip(',');return '\n'.join(lines+['    );','}',''])
def main():
 p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');p.add_argument('--output',type=Path,default=DEFAULT);a=p.parse_args();content=generate()
 if a.check:
  if not a.output.exists() or a.output.read_text()!=content:raise SystemExit('Metadata is stale')
 else:a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(content)
 print('Metadata: five candidate parts')
if __name__=='__main__':main()
