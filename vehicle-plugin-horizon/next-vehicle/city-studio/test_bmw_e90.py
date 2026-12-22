import json, math, unittest
from pathlib import Path

class CityGeometry:
 """Generic model-validity checks shared with the city-nou study.

 Vendored here so the E90 test module is self-contained (the city_nou study
 is not part of this branch).
 """
 def test_structure_and_materials(self):
  ids=[e['uuid'] for e in self.es];self.assertEqual(len(set(ids)),len(ids));self.assertEqual(set(ids),{x for g in self.d['outliner'] for x in g['children']})
  self.assertFalse(any('glass' in t['name'] or 'geam' in t['name'] for t in self.d['textures']))
  for e in self.es:
   if e['type']=='cube':self.assertTrue(all(a<b for a,b in zip(e['from'],e['to'])),e['name'])
   for f in e['faces'].values():self.assertTrue(0<=f['texture']<len(self.d['textures']))
 def test_arch_clearance_and_liners(self):
  for e in self.es:
   if not e['name'].startswith('Aripă ') or e['type']!='cube':continue
   a,b=e['from'],e['to']
   for zc in (-17,17):
    near=0 if a[2]<=zc<=b[2] else min(abs(a[2]-zc),abs(b[2]-zc))
    if near<5:self.assertGreaterEqual(a[1]+1e-7,5.15+math.sqrt(25-near*near))
  for e in self.es:
   if e['name'].startswith('Pasaj interior'):
    xs=[v[0] for v in e['vertices'].values()] if e['type']=='mesh' else [e['from'][0],e['to'][0]]
    self.assertLessEqual(max(abs(x) for x in xs),10.050001)

class E90Study(CityGeometry, unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.d=json.loads((Path(__file__).parent/'horizon_bmw_e90_studiu.bbmodel').read_text());cls.es=cls.d['elements']
  # Legacy clearance checks consume boxes; use conservative mesh bounds.
  for e in cls.es:
   if e['type']=='mesh' and e['name'].startswith('Spătar față '):
    vertices=list(e['vertices'].values())
    e['from']=[min(p[i] for p in vertices) for i in range(3)]
    e['to']=[max(p[i] for p in vertices) for i in range(3)]
 def test_seats_and_wheels(self):
  names=[e['name'] for e in self.es]
  for prefix in ('Pernă ','Spătar ','Tetieră '):self.assertEqual(sum(n.startswith(prefix) for n in names),5)
  wheels=[g for g in self.d['groups'] if g['name'].startswith('Roată ')]
  self.assertEqual(len(wheels),4)
  for wheel in wheels:self.assertLess(abs(wheel['origin'][0])+1.35,14)
 def test_reference_features(self):
  names=[e['name'] for e in self.es]
  self.assertIn('E90 nou capotă profilată',names)
  self.assertEqual(sum(n.startswith('E90 nou grilă interior ') for n in names),2)
  # E90 facelift face: two projectors per side, each with interior+exterior lens.
  self.assertEqual(sum(n.startswith(('E90 nou far interior ','E90 nou far exterior ')) for n in names),10)
  self.assertEqual(sum(n.startswith('Spiță ') for n in names),40)
  self.assertFalse(any(n.startswith('Geam ') or n in ('Parbriz','Lunetă') for n in names))
 def test_tapered_nose_joins_hood(self):
  es={e['name']:e for e in self.es};hood=list(es['E90 nou capotă profilată']['vertices'].values())
  for side,label in ((-1,'stânga'),(1,'dreapta')):
   corner=list(es['E90 nou colț bot '+label]['vertices'].values())
   for point in ([side*14,14.05,9],[side*14,12.806,23.5],[side*12.45,11.85,26.15]):self.assertIn(point,hood)
   self.assertIn([side*12.45,11.85,26.15],corner)
 def test_rear_bulkhead_and_driver_left(self):
  es={e['name']:e for e in self.es}
  # The wheel is a separately rendered game part, not baked into the body.
  self.assertFalse(any('volan' in e['name'].lower() for e in self.es))
  for side in ('stânga','dreapta'):
   self.assertAlmostEqual(es['Spătar față '+side]['to'][1],14.75)
   self.assertGreater(es['Tetieră față '+side]['to'][1],es['Spătar față '+side]['to'][1])
   self.assertLess(es['Tetieră față '+side]['to'][1],min(v[1] for v in es['E90 plafon arcuit']['vertices'].values()))
  self.assertLess(es['Poliță spate']['from'][2],-15.2)
  self.assertGreater(es['Poliță spate']['to'][2],-12.2)
  self.assertLessEqual(es['Perete spate jos']['from'][1],6)
  self.assertGreaterEqual(es['Perete spate jos']['to'][1],es['Perete spate habitaclu']['from'][1])
  self.assertGreaterEqual(es['Perete spate habitaclu']['to'][1],13.4)
 def test_roof_spans_cabin(self):
  es={e['name']:e for e in self.es};roof=es['E90 plafon arcuit']
  vs=list(roof['vertices'].values())
  self.assertAlmostEqual(min(v[0] for v in vs),-13.2);self.assertAlmostEqual(max(v[0] for v in vs),13.2)
  self.assertAlmostEqual(min(v[2] for v in vs),-11.45);self.assertGreater(max(v[2] for v in vs),5.3)
  apex=max(v[1] for v in vs);self.assertGreater(apex,22.9)   # crowned real-sedan arc
  wing=min(v[1] for v in vs if abs(abs(v[0])-13.2)<1e-6);self.assertLess(wing,22.35)
  for side in (-1,1):
   self.assertNotIn('E90 nou ramă laterală '+str(side),es)   # roof edge stays bare red sheet metal
   for end,z in (('A',4.85),('C',-10.35)):
    pts=list(es['E90 nou montant '+end+' '+str(side)]['vertices'].values())
    top=any(abs(v[2]-z)<.75 and 20.9<v[1]<22.7 for v in pts)
    self.assertTrue(top);self.assertTrue(any(v[1]<14.5 for v in pts))
 def test_pillar_and_sill_clearance(self):
  es={e['name']:e for e in self.es}
  for side,label in ((-1,'stânga'),(1,'dreapta')):
   for part,z in (('A',10.5),('C',-16.65)):
    verts=list(es[f'E90 nou montant {part} {side}']['vertices'].values())
    self.assertLessEqual(max(abs(v[0]) for v in verts),14)
    bottom=[v for v in verts if v[1]<14.5];self.assertAlmostEqual(sum(v[2] for v in bottom)/len(bottom),z,delta=.9)
   sill=es['E90 nou prag '+label];self.assertGreater(sill['from'][2],-11.45);self.assertLess(sill['to'][2],11.45)
  # The windshield base is now closed by the deck itself (no separate bar).
  deck=es['E90 nou punte bord'];zs=[v[2] for v in list(deck['vertices'].values())]
  self.assertLessEqual(min(zs),10.5);self.assertGreaterEqual(max(zs),10.5)
  es_lun=es['E90 nou ramă lunetă jos']
  self.assertLessEqual(es_lun['from'][2],-16.65);self.assertGreaterEqual(es_lun['to'][2],-16.65)
 def test_body_cubes_do_not_intersect_tires(self):
  import math
  wheels={child for node in self.d['outliner'] if any(g['uuid']==node['uuid'] and g['name'].startswith('Roată ') for g in self.d['groups']) for child in node['children']}
  for e in self.es:
   if e['uuid'] in wheels or e['type']!='cube':continue
   a,b=e['from'],e['to']
   for x in (-11.95,11.95):
    if b[0]<=x-1.8 or a[0]>=x+1.8:continue
    for z in (-17,17):
     dy=max(a[1]-5.15,0,5.15-b[1]);dz=max(a[2]-z,0,z-b[2])
     self.assertGreaterEqual(dy*dy+dz*dz,25-1e-6,e['name'])
 def test_footwell_and_extended_red_fenders(self):
  es={e['name']:e for e in self.es}
  for name in ('ambreiaj','frână','accelerație'):
   pedal=es['Pedală '+name]
   self.assertGreater(pedal['from'][0],0) # left-hand driver faces +Z
   self.assertGreaterEqual(pedal['from'][1],es['Podea zona pedale']['to'][1])
  floor=es['Podea zona pedale'];wall=es['Perete față habitaclu']
  self.assertLessEqual(wall['from'][2],floor['to'][2])
  self.assertLessEqual(wall['from'][1],floor['to'][1])
  self.assertFalse(any(n.startswith(('Pasaj interior','Tavan pasaj','Carenaj interior')) for n in es))
  for side,label in ((-1,'stânga'),(1,'dreapta')):
   fenders=[e for n,e in es.items() if n.startswith('Aripă '+label+' ') and e['type']=='cube']
   self.assertTrue(fenders)
   for e in fenders:
    mid=(e['from'][2]+e['to'][2])/2
    near=any(abs(mid-z)<=6.0 for z in (-17,17))
    inner=e['to'][0] if side<0 else e['from'][0]
    self.assertAlmostEqual(inner,side*(10.0 if near else 12.8))
 def test_wheelhouse_panels_join_floor_avoid_seats_and_tires(self):
  es={e['name']:e for e in self.es}
  seats=[e for e in self.es if e['name'].startswith(('Pernă ','Spătar ','Tetieră '))]
  fenders=[e for e in self.es if e['type']=='cube' and e['name'].startswith('Aripă ')]
  for f in fenders:
   for seat in seats:
    self.assertFalse(all(min(f['to'][i],seat['to'][i])-max(f['from'][i],seat['from'][i])>1e-7 for i in range(3)),(f['name'],seat['name']))
  for side,label in ((-1,'stânga'),(1,'dreapta')):
   for z in (-17,17):
    wall=es[f'Prelungire roșie pasaj {label} {z}'];foot=es[f'Legătură podea pasaj {label} {z}']
    a,b=wall['from'],wall['to']
    self.assertLessEqual(a[1],3.4);self.assertLessEqual(a[1],foot['to'][1]);self.assertGreaterEqual(b[1],10.8)
    mats={t['name'].removesuffix('.png'):int(t['id']) for t in self.d['textures']}
    self.assertEqual(wall['faces']['east' if side<0 else 'west']['texture'],mats['seat' if z<0 else 'trim'])
    self.assertEqual(wall['faces']['west' if side<0 else 'east']['texture'],mats['rubber'])
    self.assertEqual(wall['faces']['up']['texture'],mats['rubber'])
    for f in fenders:
     if f['name'].startswith('Aripă '+label+' ') and f['from'][2]<-11.25 and f['to'][2]>-15.35:
      for face in ('up','north','south','west' if side<0 else 'east'):
       self.assertEqual(f['faces'][face]['texture'],mats['red'])
    self.assertLessEqual(a[2],z-5.55);self.assertGreaterEqual(b[2],z+5.55)
    self.assertLess(max(abs(a[0]),abs(b[0])),10.15)
    for seat in seats:
     c,d=seat['from'],seat['to']
     self.assertFalse(all(min(b[i],d[i])-max(a[i],c[i])>1e-7 for i in range(3)),(wall['name'],seat['name']))
 def test_rear_interior_finish_and_floor_join(self):
  es={e['name']:e for e in self.es}
  for side,label in ((-1,'stânga'),(1,'dreapta')):
   wall=es[f'Prelungire roșie pasaj {label} -17'];wing=es['Podea laterală '+str(side)]
   self.assertLessEqual(wall['from'][1],wing['from'][1]);self.assertGreater(wall['to'][2],wing['from'][2])
   self.assertGreater(min(wall['to'][0],wing['to'][0])-max(wall['from'][0],wing['from'][0]),0)
   skin=es['E90 nou flanc superior '+label];self.assertEqual(skin['type'],'mesh')
 def test_rear_upper_corner_fillers_are_interior_and_clear_tires(self):
  es={e['name']:e for e in self.es}
  for side in (-1,1):
   e=es['Închidere colț superior banchetă '+str(side)]
   self.assertLessEqual(max(abs(e['from'][0]),abs(e['to'][0])),12.62)
   self.assertGreater(e['from'][1],5.15+5.0)
   self.assertLessEqual(e['from'][2],-11.5)
   self.assertGreaterEqual(e['to'][2],-11.0)
 def test_rear_upholstery_does_not_extend_into_wheel_opening(self):
  es={e['name']:e for e in self.es}
  wall=es['Perete spate habitaclu']
  self.assertGreaterEqual(wall['from'][0],-10.0)
  self.assertLessEqual(wall['to'][0],10.0)
  for side in (-1,1):
   panel=es['Panou ușă spate'+str(side)]
   self.assertGreaterEqual(panel['from'][2],-11.0)
   backing=es[f"Prelungire roșie pasaj {'stânga' if side<0 else 'dreapta'} -17"]
   self.assertLessEqual(backing['from'][2],wall['from'][2])
   self.assertGreaterEqual(backing['to'][2],wall['to'][2])
 def test_fenders_keep_rounded_profile(self):
  for label in ('stânga','dreapta'):
   fenders=[e for e in self.es if e['type']=='cube' and e['name'].startswith('Aripă '+label+' ')]
   for axle in (-17,17):
    heights=[e['from'][1] for e in fenders if e['from'][2] < axle+5 and e['to'][2] > axle-5]
    self.assertGreaterEqual(len(set(round(y,2) for y in heights)),5)
 def test_arch_edges_connect_inward_to_black_backing(self):
  es={e['name']:e for e in self.es}
  for side,label in ((-1,'stânga'),(1,'dreapta')):
   pieces=[e for e in self.es if e['type']=='cube' and e['name'].startswith('Aripă '+label+' ')]
   for axle in (-17,17):
    wall=es[f'Prelungire roșie pasaj {label} {axle}']
    for z in (axle-5.75,axle+5.75):
     covered=[e for e in pieces if e['from'][2]<=z<=e['to'][2] and (e['to'][0]>=wall['from'][0] if side<0 else e['from'][0]<=wall['to'][0])]
     self.assertTrue(covered,(label,axle,z))
     self.assertTrue(any(e['from'][1]<=6.0 and e['to'][1]>=10.8 for e in covered))
 def test_lower_arch_steps_reach_inner_backing(self):
  es={e['name']:e for e in self.es}
  for side,label in ((-1,'stânga'),(1,'dreapta')):
   for axle in (-17,17):
    for end in (0,1):
     e=es[f'Prelungire treaptă jos {label} {axle} {end}']
     self.assertEqual(e['from'][1],4.0)
     self.assertGreater(e['to'][1],5.893)
     self.assertTrue(e['to'][2]<=axle-5 if end==0 else e['from'][2]>=axle+5)
     self.assertEqual(e['from'][0] if side>0 else e['to'][0],side*10.0)
 def test_rear_arch_upholstery_stays_inside_and_above_tire(self):
  es={e['name']:e for e in self.es}
  for side,label in ((-1,'stânga'),(1,'dreapta')):
   top=es['Finisaj pasaj spate sus '+label]
   self.assertNotIn('Finisaj pasaj spate capăt '+label,es)
   for part in (top,):
    self.assertLessEqual(max(abs(part['from'][0]),abs(part['to'][0])),12.78)
    self.assertGreaterEqual(min(abs(part['from'][0]),abs(part['to'][0])),10.0)
   self.assertGreater(top['from'][1],10.82)
 def test_three_rear_seats_and_two_front_seats(self):
  es={e['name']:e for e in self.es}
  for name in ('față stânga','față dreapta','spate stânga','spate mijloc','spate dreapta'):
   for prefix in ('Pernă ','Spătar ','Tetieră '): self.assertIn(prefix+name,es)
  rear=[es['Pernă spate '+side] for side in ('stânga','mijloc','dreapta')]
  self.assertEqual(len([e for e in self.es if e['name'].startswith('Pernă ')]),5)
  self.assertAlmostEqual(rear[0]['from'][0],-12.28)
  self.assertAlmostEqual(rear[-1]['to'][0],12.28)
  for left,right in zip(rear,rear[1:]): self.assertLessEqual(left['to'][0],right['from'][0])
 def test_thick_seats_and_black_rear_closure(self):
  es={e['name']:e for e in self.es}
  for row,positions in (('față',('stânga','dreapta')),('spate',('stânga','mijloc','dreapta'))):
   for side in positions:
    cushion=es[f'Pernă {row} {side}'];back=es[f'Spătar {row} {side}']
    self.assertGreaterEqual(cushion['to'][1]-cushion['from'][1],1.0)
    back_start=es[f'Extensie spătar {row} {side}']['from'][2] if row=='spate' and side!='mijloc' else back['from'][2]
    self.assertGreaterEqual(back['to'][2]-back_start,1)
  textures={t['name'].removesuffix('.png'):int(t['id']) for t in self.d['textures']}
  shelf=es['Poliță neagră banchetă'];backing=es['Închidere neagră banchetă']
  self.assertEqual(shelf['faces']['up']['texture'],textures['trim'])
  self.assertEqual(backing['faces']['south']['texture'],textures['trim'])
  self.assertLessEqual(shelf['from'][2],backing['from'][2])
  self.assertGreaterEqual(shelf['to'][2],backing['to'][2])
 def test_rear_bench_maximum_rearward_position_clears_arch(self):
  es={e['name']:e for e in self.es}
  for side in ('stânga','mijloc','dreapta'):
   for prefix in ('Pernă ','Spătar ','Tetieră '):
    part=es[prefix+'spate '+side]
    self.assertGreaterEqual(part['from'][2],-11.5)
    if side=='mijloc' and prefix!='Tetieră ': self.assertLess(part['from'][2],-11.4)
   if side!='mijloc':
    self.assertLess(es['Extensie pernă spate '+side]['from'][2],-11.4)
    self.assertLess(es['Extensie spătar spate '+side]['from'][2],-11.4)
 def test_rear_seat_depth_matches_front_without_moving_arches(self):
  es={e['name']:e for e in self.es}
  front=es['Pernă față stânga'];depth=front['to'][2]-front['from'][2]
  for side in ('stânga','mijloc','dreapta'):
   seat=es['Pernă spate '+side]
   start=es['Extensie pernă spate '+side]['from'][2] if side!='mijloc' else seat['from'][2]
   self.assertAlmostEqual(seat['to'][2]-start,depth+1.0)
   self.assertLess(seat['to'][2],front['from'][2])
 def test_interior_layout_and_clearance(self):
  es={e['name']:e for e in self.es}
  rear=es['Pernă spate mijloc'];front=es['Spătar față stânga']
  self.assertGreaterEqual(front['from'][2]-rear['to'][2],3.6)
  for side in ('stânga','dreapta'):
   seat=es['Pernă față '+side];back=es['Spătar față '+side]
   self.assertGreater(es['E90 nou bord față']['from'][2]-seat['to'][2],1.5)
   self.assertLessEqual(back['to'][2],seat['to'][2])
   self.assertGreaterEqual(seat['to'][1],es['Podea habitaclu']['to'][1])
  for side in ('stânga','mijloc','dreapta'):
   pad=es['Pernă spate '+side];back=es['Spătar spate '+side]
   self.assertLess(back['from'][2],pad['to'][2])
   self.assertGreater(back['to'][2],pad['from'][2])
 def test_full_door_lining_covers_red_and_clears_pillar(self):
  es={e['name']:e for e in self.es}
  for side in (-1,1):
   for row in ('față','spate'):
    panel=es['Panou ușă '+row+str(side)]
    self.assertEqual(panel['from'][1],6.0)
    self.assertEqual(panel['to'][1],13.8)
    self.assertGreater(panel['from'][2],-11.5)
    for prefix in ('Inserție ușă ','Cotieră '):
     e=es[prefix+row+str(side)]
     self.assertAlmostEqual((e['from'][2]+e['to'][2])/2,(panel['from'][2]+panel['to'][2])/2)
  for side in (-1,1):
   pillar=es['Montant central '+str(side)]
   self.assertGreaterEqual(es['Panou ușă față'+str(side)]['from'][2],pillar['to'][2])
   self.assertLessEqual(es['Panou ușă spate'+str(side)]['to'][2],pillar['from'][2])
 def test_inner_windshield_base_masks_hood_edge(self):
  es={e['name']:e for e in self.es};deck=es['E90 nou punte bord']
  vs=list(deck['vertices'].values())
  top=max(v[1] for v in vs);self.assertGreaterEqual(top,14.0)  # caps the hood's rear edge
  zs=[v[2] for v in vs];self.assertGreaterEqual(max(zs),10.5);self.assertLessEqual(min(zs),9.5)
  xs=[v[0] for v in vs];self.assertGreaterEqual(max(xs),12.7);self.assertLessEqual(min(xs),-12.7)
 def test_dashboard_does_not_protrude_through_hood(self):
  es={e['name']:e for e in self.es}
  self.assertLessEqual(es['E90 nou bord față']['to'][2],8.2)   # face stays off the bonnet edge
  self.assertGreaterEqual(es['E90 nou bord față']['from'][2],7.2)
  self.assertLess(es['E90 nou bord față']['from'][2],8.2)
  self.assertGreaterEqual(es['Coloană direcție']['to'][2],es['E90 nou bord față']['from'][2])
  self.assertLessEqual(es['Panou inferior bord']['to'][1],11.85)
  self.assertLessEqual(es['Panou inferior bord']['to'][2],es['Perete față habitaclu']['from'][2])
 def test_center_pillars_align_to_door_seams(self):
  es={e['name']:e for e in self.es}
  for side,label in ((-1,'stânga'),(1,'dreapta')):
   pillar=es['Montant central '+str(side)]
   seam=es['E90 nou rost ușă '+label+' 1']
   seam_center=(seam['from'][2]+seam['to'][2])/2
   self.assertLess(pillar['from'][2],seam_center)
   self.assertGreater(pillar['to'][2],seam_center)
   self.assertLessEqual(pillar['to'][2],-1.0)
   self.assertGreaterEqual(pillar['from'][2],-1.7)
 def test_pillar_is_behind_front_seat_and_center_console_is_usable(self):
  es={e['name']:e for e in self.es}
  for side in (-1,1):
   back=es['Spătar față '+('stânga' if side<0 else 'dreapta')]
   pillar=es['Montant central '+str(side)]
   self.assertTrue(back['to'][0]<=pillar['from'][0] or back['from'][0]>=pillar['to'][0])
   mirror=es['E90 nou oglindă '+str(side)];self.assertLessEqual(max(abs(v[0]) for v in mirror['vertices'].values()),15.5)
  arm=es['Cotieră centrală'];gear=es['Manetă schimbător'];console=es['Consolă centrală']
  self.assertLess(arm['to'][2],gear['from'][2]);self.assertGreaterEqual(arm['from'][2],console['from'][2]);self.assertLessEqual(gear['to'][2],console['to'][2])
  self.assertGreaterEqual(console['to'][2],es['E90 nou bord față']['from'][2]);self.assertGreaterEqual(console['to'][2],es['Perete față habitaclu']['from'][2])
  self.assertLessEqual(console['to'][1],es['E90 nou bord față']['from'][1]);self.assertGreaterEqual(arm['from'][2],es['Spătar față stânga']['from'][2])
  header=list(es['E90 plafon arcuit']['vertices'].values());self.assertGreaterEqual(es['E90 nou suport oglindă interioară']['to'][1],min(v[1] for v in header)-0.02);self.assertIn('E90 nou suprafață oglindă interioară',es)
 def test_door_panels_are_symmetric_and_clear_seats(self):
  es={e['name']:e for e in self.es}
  for row in ('față','spate'):
   for prefix in ('Panou ușă ','Inserție ușă ','Cotieră ','Mâner interior '):
    left=es[prefix+row+'-1'];right=es[prefix+row+'1']
    self.assertAlmostEqual(left['from'][0],-right['to'][0])
    self.assertAlmostEqual(left['to'][0],-right['from'][0])
    self.assertEqual(left['from'][1:],right['from'][1:])
    self.assertEqual(left['to'][1:],right['to'][1:])
   for side in (-1,1):
    panel=es['Panou ușă '+row+str(side)]
    for seat in (e for e in self.es if e['name'].startswith(('Pernă ','Spătar '))):
     self.assertFalse(all(min(panel['to'][i],seat['to'][i])-max(panel['from'][i],seat['from'][i])>1e-7 for i in range(3)),(panel['name'],seat['name']))
 def test_reference_dashboard_and_door_alignment(self):
  es={e['name']:e for e in self.es}
  for n in ('E90 nou radio bord','E90 nou bandă crom bord','E90 nou aerator bord -1','E90 nou aerator bord 1','Ceas bord 0','Ceas bord 1'):self.assertIn(n,es)
  for side in (-1,1):
   front=es['Panou ușă față'+str(side)];rear=es['Panou ușă spate'+str(side)]
   seam=es['E90 nou rost ușă '+('stânga' if side<0 else 'dreapta')+' 1']
   self.assertLessEqual(rear['to'][2],seam['from'][2]);self.assertGreaterEqual(front['from'][2],seam['to'][2])
   for row in ('față','spate'):
    panel=es['Panou ușă '+row+str(side)]
    for prefix in ('Inserție ușă ','Cotieră ','Mâner interior '):
     item=es[prefix+row+str(side)];self.assertGreaterEqual(item['from'][2],panel['from'][2]);self.assertLessEqual(item['to'][2],panel['to'][2])
 def test_front_and_rear_lamp_clusters_are_separate_and_mirrored(self):
  es={e['name']:e for e in self.es}
  for prefix in ('E90 nou far carcasă ','E90 nou stop ','E90 nou carcasă stop '):
   left=es[prefix+'-1'];right=es[prefix+'1'];self.assertEqual(left['type'],'mesh');self.assertEqual(right['type'],'mesh')
   reflected={(-round(v[0],6),round(v[1],6),round(v[2],6)) for v in left['vertices'].values()}
   self.assertEqual(reflected,{(round(v[0],6),round(v[1],6),round(v[2],6)) for v in right['vertices'].values()})
  for side in (-1,1):
   self.assertIn('E90 nou marșarier '+str(side),es)
   for i in (0,1):
    for prefix in ('E90 nou far exterior ','E90 nou far interior '):
     a=es[prefix+'-1 '+str(i)];b=es[prefix+'1 '+str(i)]
     self.assertEqual(a['type'],'mesh');self.assertEqual(b['type'],'mesh')
     self.assertEqual({(-round(v[0],6),round(v[1],6),round(v[2],6)) for v in a['vertices'].values()}, {(round(v[0],6),round(v[1],6),round(v[2],6)) for v in b['vertices'].values()})
 def test_floor_extensions_match_centre_and_clear_wheels(self):
  es={e['name']:e for e in self.es};centre=es['Podea șasiu']
  self.assertEqual(centre['from'],[-9.65,3.4,-25])
  self.assertEqual(centre['to'],[9.65,5,25])
  fillers=[e for e in self.es if e['name'].startswith('Umplere podea nouă ')]
  self.assertEqual(len(fillers),6)
  for e in fillers:
   self.assertEqual(e['from'][1],centre['from'][1])
   self.assertEqual(e['to'][1],centre['to'][1])
   self.assertGreaterEqual(e['from'][2],centre['from'][2])
   self.assertLessEqual(e['to'][2],centre['to'][2])
   for z in (-17,17):
    self.assertTrue(e['to'][2]<=z-5.05 or e['from'][2]>=z+5.05,e['name'])
  for side in (-1,1):
   self.assertEqual(es[f'Umplere podea nouă {side} față']['to'][2],centre['to'][2])
   self.assertEqual(es[f'Umplere podea nouă {side} spate']['from'][2],centre['from'][2])
 def test_thicker_wheels_remain_inside_fenders_and_clear_wheelhouse(self):
  for side in (-1,1):
   for z in (-17,17):
    tire=next(e for e in self.es if e['name']==f'Anvelopă {side} {z}')
    xs=[abs(v[0]) for v in tire['vertices'].values()]
    self.assertAlmostEqual(min(xs),10.15)
    self.assertAlmostEqual(max(xs),13.75)
    self.assertAlmostEqual(max(xs)-min(xs),3.6)
    for name in (f'Jantă {side} {z}',f'Butuc {side} {z}'):
     e=next(e for e in self.es if e['name']==name)
     self.assertLess(max(abs(v[0]) for v in e['vertices'].values()),14)
    for e in self.es:
     if e['name'].startswith(f'Spiță {side} {z} '):
      self.assertLess(max(abs(v[0]) for v in e['vertices'].values()),14)
 def test_boot_lip_and_seams_stay_in_body(self):
  es={e['name']:e for e in self.es}
  # The diagonal 'E90 nou contur portbagaj' beams were dropped deliberately:
  # they crossed the lamp lenses. The hull lip and lower shut line remain.
  for n in ('E90 umbră muchie portbagaj','E90 linie portbagaj sus'):self.assertIn(n,es)
  self.assertFalse(any('logo' in e['name'].lower() for e in self.es))
 def test_rebuilt_rear_and_logan_plates(self):
  import base64
  es={e['name']:e for e in self.es}
  for name in ('E90 nou panou spate','E90 nou portbagaj','E90 nou bară spate','E90 nou mâner portbagaj'):self.assertIn(name,es)
  self.assertFalse(any('logo' in e['name'].lower() for e in self.es))
  for side in (-1,1):
   for name in ('E90 nou stop ','E90 nou carcasă stop '):
    e=es[name+str(side)];self.assertLessEqual(max(abs(v[0]) for v in e['vertices'].values()),14)
   for name in ('E90 nou LED stop orizontal ','E90 nou LED stop vertical '):
    self.assertIn(name+str(side),es)
  plate=next(t for t in self.d['textures'] if t['name']=='plate_ro.png')
  expected=Path(__file__).resolve().parents[3]/'exports/dacia-logan-editor/assets/daciapolice/textures/item/logan_plate.png'
  self.assertEqual(base64.b64decode(plate['source'].split(',')[1]),expected.read_bytes())
  for name,face in (('față','south'),('spate','north')):self.assertEqual(es['E90 nou număr '+name]['faces'][face]['texture'],int(plate['id']))
if __name__=='__main__':unittest.main()
