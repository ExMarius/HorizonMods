#!/usr/bin/env python3
"""Offline orientation-only search for new rigid-body display bases.

Requires numpy. Enumerates bases induced by each existing cuboid orientation
and each vanilla element orientation, then solves a minimum set cover. It
ignores coordinates, item bounds, UVs, tint and client rendering, and rounds
matrices: this is a numerical audit, not proof of render fidelity or an export.
Nothing is installed or changed by running it.
"""
import sys,json,zipfile,collections
import audit_exact_candidates as a
import numpy as np
from pathlib import Path
r=Path(__file__).resolve().parent/'assets/experimental-nested-merges'; parts=json.loads((r/'cl1000-cereale-manifest.json').read_text())['parts'];z=zipfile.ZipFile(r/'cl1000-cereale-parts.zip'); groups={}
for p in parts:
 if p['bone'] not in ('body','seat_driver'): continue
 d=json.loads(z.read('assets/vehicle/models/item/'+p['item_model'].split(':')[1]+'.json'))
 for e in d['elements']:
  rot=e.get('rotation'); assert not rot or not rot.get('rescale',False)
  mat=np.array(a.euler(p['rotation_degrees_xyz']))
  if rot: mat=mat@np.array(a.rot(rot['axis'],rot['angle']))
  key=tuple(np.round(mat,7).ravel());groups[key]=groups.get(key,0)+1
print('unique orientations',len(groups),'cubes',sum(groups.values()))
mats=np.array([np.array(k).reshape(3,3) for k in groups]);opts=np.unique(np.round(np.array(a.OPTIONS),7),axis=0); print('options',len(opts))
candidates={}
for mat in mats:
 for o in opts:
  base=mat@o.T; candidates.setdefault(tuple(np.round(base,6).ravel()),base)
print('basis candidates',len(candidates)); masks={}
for b in candidates.values():
 rel=np.einsum('ij,njk->nik',b.T,mats); matches=(np.max(np.abs(rel[:,None,:,:]-opts[None,:,:,:]),axis=(2,3))<1e-6).any(axis=1);mask=sum((1<<i) for i,v in enumerate(matches) if v)
 masks.setdefault(mask,b)
print('coverage masks',len(masks),'max',max(x.bit_count() for x in masks))
allmask=(1<<len(mats))-1; bybit=[[m for m in masks if m>>i&1] for i in range(len(mats))];best=[99,None];vis={}
def dfs(rem,chosen):
 if not rem:
  if len(chosen)<best[0]:best[:]=[len(chosen),chosen];print('best',best[0],flush=True)
  return
 if len(chosen)>=best[0]-1 or vis.get(rem,99)<=len(chosen):return
 vis[rem]=len(chosen); indexes=[i for i in range(len(mats)) if rem>>i&1];i=min(indexes,key=lambda x:len(bybit[x]));
 for m in sorted(bybit[i],key=lambda m:-(m&rem).bit_count()):dfs(rem&~m,chosen+[m])
dfs(allmask,[]);print('minimum orientation-only bases (numerical):',best[0]); print('Candidate cover sizes can overlap; UV, bounds and rendering not checked.')
