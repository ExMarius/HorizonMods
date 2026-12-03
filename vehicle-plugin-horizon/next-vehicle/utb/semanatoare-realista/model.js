import * as THREE from 'three';
// A visual concept in Blockbench-sized units. Meshes are not yet an in-game export.
export function createSeeder(){
 const root=new THREE.Group(); root.name='semanatoare';
 const mat=(color,metalness=0,roughness=.7)=>new THREE.MeshStandardMaterial({color,metalness,roughness});
 const blue=mat(0x17639b,.5,.42), light=mat(0x2986b8,.4,.48), edge=mat(0x0e3d64,.55,.48), iron=mat(0x66777b,.75,.45), pale=mat(0xb8c5c1,.65,.45), rubber=mat(0x202422,.02,.96), hose=mat(0x30342e,.03,.88), warning=mat(0xd69a28,.3,.55), red=mat(0xb73d27,.3,.6);
 function box(p,name,position,size,m){const o=new THREE.Mesh(new THREE.BoxGeometry(...size),m);o.name=name;o.position.set(...position);p.add(o);return o}
 function rod(p,name,a,b,r,m){const a1=new THREE.Vector3(...a),b1=new THREE.Vector3(...b),d=b1.clone().sub(a1);const o=new THREE.Mesh(new THREE.CylinderGeometry(r,r,d.length(),10),m);o.position.copy(a1).add(b1).multiplyScalar(.5);o.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),d.normalize());o.name=name;p.add(o);return o}
 function beam(p,name,a,b,width,depth,m){const a1=new THREE.Vector3(...a),b1=new THREE.Vector3(...b),d=b1.clone().sub(a1);const o=box(p,name,a1.clone().add(b1).multiplyScalar(.5).toArray(),[width,d.length(),depth],m);o.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),d.normalize());return o}
 function cylinder(p,name,pos,radius,length,m){const o=new THREE.Mesh(new THREE.CylinderGeometry(radius,radius,length,32),m);o.rotation.z=Math.PI/2;o.position.set(...pos);o.name=name;p.add(o);return o}
 function panel(p,name,vertices,m){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(vertices.flat(),3));g.setIndex([0,1,2,0,2,3]);g.computeVertexNormals();let mm=m.clone();mm.side=THREE.DoubleSide;const o=new THREE.Mesh(g,mm);o.name=name;p.add(o);return o}
 // Welded frame and axle under a tapered, closed seed hopper.
 for(const z of [-5.5,5.5])box(root,'traversa',[0,7.7,z],[57,1.5,1.5],edge);
 for(const x of [-23,-14,0,14,23])box(root,'longeron',[x,7.7,0],[1.2,1.5,13],blue);
 rod(root,'ax roti',[-30,5.5,0],[30,5.5,0],.36,iron);
 const h=22.5,lo=11.1,zt=6.4,zb=3.2;
 for(const s of [-1,1]){
  panel(root,'perete inclinat',[[-27,lo,s*zb],[27,lo,s*zb],[27,h,s*zt],[-27,h,s*zt]],blue);
  panel(root,'capat buncar',[[s*27,lo,-zb],[s*27,lo,zb],[s*27,h,zt],[s*27,h,-zt]],blue);
  box(root,'bordura capac',[0,h,s*zt],[55,.65,.8],light);
  box(root,'intarire laterala',[s*27.2,16.8,0],[.7,11.4,1],edge);
 }
 box(root,'fund buncar',[0,lo,0],[54,.8,6.4],edge);
 for(let i=0;i<3;i++){
  const x=(i-1)*18;box(root,'capac profilat',[x,23,0],[17.7,1.1,13.8],blue);
  box(root,'margine capac',[x,23.6,0],[17.4,.22,13.4],light);
  box(root,'maner',[x,24.1,3.7],[2.3,.35,.5],edge);
  for(const side of [-1,1])rod(root,'balama',[x+side*5,23.3,-7],[x+side*5+1.2,23.3,-7],.35,pale);
 }
 // Small identification and safety plates, applied as independent mounted panels.
 function label(text,background,foreground){
  const c=document.createElement('canvas');c.width=512;c.height=128;const ctx=c.getContext('2d');ctx.fillStyle=background;ctx.fillRect(0,0,512,128);ctx.strokeStyle=foreground;ctx.lineWidth=5;ctx.strokeRect(5,5,502,118);ctx.fillStyle=foreground;ctx.font='bold 66px sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(text,256,67);const texture=new THREE.CanvasTexture(c);texture.colorSpace=THREE.SRGBColorSpace;return new THREE.MeshStandardMaterial({map:texture,roughness:.8,side:THREE.DoubleSide});
 }
 const plate=new THREE.Mesh(new THREE.PlaneGeometry(7,1.7),label('HORIZON SUP','#f3f2df','#17334a'));plate.position.set(17,19.6,5.72);plate.rotation.x=-Math.atan2(zt-zb,h-lo);root.add(plate);
 const safety=new THREE.Mesh(new THREE.PlaneGeometry(3.6,1.7),label('ATENȚIE','#e7b93c','#30352e'));safety.position.set(-19,19.4,5.67);safety.rotation.x=-Math.atan2(zt-zb,h-lo);root.add(safety);
 for(const x of [-23,-11,0,11,23]){
  beam(root,'profil spate',[x,11.6,3.42],[x,22.2,6.39],.27,.3,light);
 }
 // Feed and structural rails behind the bin.
 box(root,'dozare',[0,10,1.8],[54,1.8,2.6],edge);
 box(root,'bara brate',[0,7,6],[55,1.1,1.1],light);
 box(root,'protectie spate',[0,5.8,11],[57,.65,.65],light);
 for(const x of [-25,-12,0,12,25])beam(root,'suport bara',[x,7,6],[x,5.8,11],.5,.5,light);
 // Independent flexible pipes, springs and two staggered lines of coulters.
 for(let i=0;i<21;i++){
  const x=(i-10)*2.45, end=i%2?9.6:7.4;
  box(root,'dozator',[x,10,2.6],[1.2,2,1.35],iron);
  const path=new THREE.CatmullRomCurve3([new THREE.Vector3(x,9.4,2.9),new THREE.Vector3(x,7,3.9),new THREE.Vector3(x,4.2,end-1),new THREE.Vector3(x,2.2,end)]);
  const tube=new THREE.Mesh(new THREE.TubeGeometry(path,12,.24,8,false),hose);tube.name='tub flexibil';root.add(tube);
  beam(root,'brat brazdar',[x,7,5.8],[x,2.1,end],.38,.42,edge);
  rod(root,'tija arc',[x,7,6],[x,3.6,end-.7],.13,pale);
  const spring=new THREE.CurvePath();let pts=[];for(let t=0;t<=24;t++){let f=t/24;pts.push(new THREE.Vector3(x+Math.cos(f*Math.PI*8)*.32,6.8-f*2,6.1+f*.8+Math.sin(f*Math.PI*8)*.32))}const coil=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),48,.075,6,false),iron);coil.name='arc';root.add(coil);
  const disc=cylinder(root,'disc brazdar',[x,1.65,end],1.5,.32,iron);disc.rotation.z=Math.PI/2;
  cylinder(root,'butuc brazdar',[x+.2,1.65,end],.36,.3,pale);
 }
 // Hinged drawbar uses the same preview kinematics as the earlier candidate.
 const drawbar=new THREE.Group();drawbar.name='bara_articulata';drawbar.position.set(0,6.5,-4);root.add(drawbar);
 for(const s of [-1,1]){beam(drawbar,'brat cupla',[s*12,0,0],[s*1.1,0,-17],1,1,blue);box(root,'lagar bara',[s*12,6.5,-4],[1.7,1.8,2],iron)}
 box(drawbar,'ochi cupla',[0,0,-18.6],[2.6,.8,2],iron);
 for(const s of [-1,1]){
  const x=s*30;const wheel=new THREE.Group();wheel.name=s<0?'roata_stanga':'roata_dreapta';wheel.position.set(x,5.5,0);root.add(wheel);
  cylinder(wheel,'anvelopa',[0,0,0],5,3.6,rubber);cylinder(wheel,'jantă exterior',[s*1.85,0,0],3.15,.24,pale);cylinder(wheel,'butuc',[s*2.02,0,0],1.1,.38,iron);
  for(let i=0;i<12;i++){const a=i*Math.PI*2/12,y=5*Math.cos(a),z=5*Math.sin(a);const tread=box(wheel,'profil pneu',[0,y,z],[3.6,.55,1.05],rubber);tread.rotation.x=a}
  for(let i=0;i<6;i++){const a=i*Math.PI/3;cylinder(wheel,'prezon',[s*2.14,1.9*Math.cos(a),1.9*Math.sin(a)],.22,.2,edge)}
  box(root,'aripa',[x,11.4,0],[4.6,.7,9.5],blue);beam(root,'suport aripa',[s*27,8,0],[x,11,0],.6,.6,edge);
  box(root,'carcasa transmisie',[s*27.8,10,-2],[1.2,4,4],warning);
  box(root,'reflector',[s*27.2,12,6.5],[1.1,1,.25],red);
 }
 const stand=new THREE.Group();stand.name='picior_sprijin';stand.position.set(14,7,-5);root.add(stand);box(stand,'picior',[0,-3.2,0],[.75,6.4,.75],iron);box(stand,'talpa',[0,-6.4,0],[3,.5,2.6],edge);
 return root;
}
