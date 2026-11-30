import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const sides=['east','west','up','down','south','north'],scale=1.1,pixel=scale/16;
export const descriptions={body:'Caroserie · fixă față de combină',seat_driver:'Volan/cabină · fixă față de combină',header_assembly:'Heder · urcă și coboară',reel:'Rabator · se învârte și urmează hederul',unloading_auger:'Tub · se deschide lateral',wheel_fl:'Roată față · se învârte',wheel_fr:'Roată față · se învârte',wheel_rl:'Roată spate · se învârte și virează',wheel_rr:'Roată spate · se învârte și virează'};
export function partPose(part,bones,headerDeg=0,pipeDeg=0,reelDeg=0,wheelDeg=0,steerDeg=0){
 const bone=bones[part.bone],pivot=new THREE.Vector3(...bone.origin).multiplyScalar(pixel),header=new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1,0,0),THREE.MathUtils.degToRad(-headerDeg));
 const anim=new THREE.Quaternion(),isWheel=part.bone.startsWith('wheel_');
 if(isWheel){const half=(['wheel_fl','wheel_fr'].includes(part.bone)?6.01342:4.29530)*pixel;pivot.x-=Math.sign(pivot.x)*half*.18}
 if(part.bone==='header_assembly')anim.copy(header);
 if(part.bone==='reel'){const hp=new THREE.Vector3(...bones.header_assembly.origin).multiplyScalar(pixel);pivot.sub(hp).applyQuaternion(header).add(hp);anim.copy(header).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1,0,0),THREE.MathUtils.degToRad(reelDeg)))}
 if(part.bone==='unloading_auger')anim.setFromAxisAngle(new THREE.Vector3(0,1,0),THREE.MathUtils.degToRad(-pipeDeg));
 if(isWheel){if(['wheel_rl','wheel_rr'].includes(part.bone))anim.setFromAxisAngle(new THREE.Vector3(0,1,0),THREE.MathUtils.degToRad(-steerDeg));anim.multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1,0,0),THREE.MathUtils.degToRad(wheelDeg)))}
 const [x,y,z]=part.rotation_degrees_xyz.map(THREE.MathUtils.degToRad),rotation=new THREE.Quaternion().setFromEuler(new THREE.Euler(x,y,z,'ZYX'));
 return {pivot,rotation:anim.multiply(rotation),wheel:isWheel};
}
function createMaterial(texture){return new THREE.MeshStandardMaterial({map:texture,side:THREE.DoubleSide,alphaTest:.1,roughness:.82})}
export function makePart(data,textures){
 const buckets=new Map();
 for(const e of data.elements){
  const size=e.to.map((n,i)=>n-e.from[i]),center=e.to.map((n,i)=>(n+e.from[i])/2-8),g=new THREE.BoxGeometry(...size),uv=g.attributes.uv;
  const names=sides.map((side,i)=>{const f=e.faces[side];if(!f)return null;const key=f.texture.slice(1),t=data.textures[key];if(!t||!textures[t])throw Error('Lipsește textura '+t);
   const [u0,v0,u1,v1]=f.uv||[0,0,16,16],pts=[[u0,16-v0],[u1,16-v0],[u0,16-v1],[u1,16-v1]],turns=((f.rotation||0)/90)%4;
   for(let k=0;k<4;k++){let j=k;for(let t=0;t<turns;t++)j=[1,3,0,2][j];uv.setXY(i*4+k,pts[j][0]/16,pts[j][1]/16)}return t});
  g.translate(...center);
  if(e.rotation){const v=e.rotation.origin.map(n=>n-8),angle=THREE.MathUtils.degToRad(e.rotation.angle),axis=e.rotation.axis,rot=new THREE.Matrix4();if(axis==='x')rot.makeRotationX(angle);else if(axis==='y')rot.makeRotationY(angle);else rot.makeRotationZ(angle);g.applyMatrix4(new THREE.Matrix4().makeTranslation(...v).multiply(rot).multiply(new THREE.Matrix4().makeTranslation(...v.map(x=>-x))))}
  const flat=g.toNonIndexed();g.dispose();
  for(let i=0;i<6;i++){if(!names[i])continue;const b=new THREE.BufferGeometry();for(const [attr,dim] of [['position',3],['normal',3],['uv',2]])b.setAttribute(attr,new THREE.BufferAttribute(flat.attributes[attr].array.slice(i*6*dim,(i+1)*6*dim),dim));if(!buckets.has(names[i]))buckets.set(names[i],[]);buckets.get(names[i]).push(b)}flat.dispose();
 }
 const root=new THREE.Group();for(const [name,arr] of buckets){const g=mergeGeometries(arr);arr.forEach(x=>x.dispose());root.add(new THREE.Mesh(g,createMaterial(textures[name])))}
 root.scale.setScalar(8*scale/16);return root;
}
