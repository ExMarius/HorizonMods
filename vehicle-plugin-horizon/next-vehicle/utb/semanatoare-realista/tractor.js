import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const faces=['east','west','up','down','south','north'],loader=new THREE.TextureLoader(),materials=new Map();
function material(name){if(!materials.has(name)){const map=loader.load('/utb-textures/'+name+'.png');map.colorSpace=THREE.SRGBColorSpace;map.magFilter=THREE.NearestFilter;map.minFilter=THREE.NearestFilter;materials.set(name,new THREE.MeshStandardMaterial({map,side:THREE.DoubleSide,alphaTest:.1,roughness:.8}))}return materials.get(name)}
async function model(name){const r=await fetch('/vehicle-model/'+name+'.json');if(!r.ok)throw Error('Modelul '+name+' nu este disponibil');return r.json()}
// Render exactly the authored Minecraft cuboids and UVs, while batching their
// triangles by texture solely in the browser. No source item JSON is changed.
function build(data,scale){const buckets=new Map();
 for(const e of data.elements){const size=e.to.map((n,i)=>n-e.from[i]),center=e.to.map((n,i)=>(n+e.from[i])/2-8);const geometry=new THREE.BoxGeometry(...size),uv=geometry.attributes.uv;
  const names=faces.map((face,i)=>{const f=e.faces[face];if(!f)return null;const t=data.textures[(f.texture||'').replace(/^#/,'')];if(!t||!t.startsWith('vehicle:item/utb_'))throw Error('Textură vehicul neacceptată: '+t);const [u0,v0,u1,v1]=f.uv||[0,0,16,16],points=[[u0,16-v0],[u1,16-v0],[u0,16-v1],[u1,16-v1]],turns=((f.rotation||0)/90)%4;for(let k=0;k<4;k++){let j=k;for(let n=0;n<turns;n++)j=[1,3,0,2][j];uv.setXY(i*4+k,points[j][0]/16,points[j][1]/16)}return t.slice('vehicle:item/utb_'.length)});
  geometry.translate(...center);if(e.rotation){const pivot=e.rotation.origin.map(x=>x-8),mat=new THREE.Matrix4(),before=new THREE.Matrix4().makeTranslation(...pivot),after=new THREE.Matrix4().makeTranslation(...pivot.map(v=>-v)),angle=THREE.MathUtils.degToRad(e.rotation.angle);if(e.rotation.axis==='x')mat.makeRotationX(angle);else if(e.rotation.axis==='y')mat.makeRotationY(angle);else mat.makeRotationZ(angle);geometry.applyMatrix4(before.multiply(mat).multiply(after))}
  const flat=geometry.toNonIndexed();geometry.dispose();for(let i=0;i<6;i++){if(!names[i])continue;const start=i*6*3,uvStart=i*6*2,part=new THREE.BufferGeometry();part.setAttribute('position',new THREE.BufferAttribute(flat.attributes.position.array.slice(start,start+18),3));part.setAttribute('normal',new THREE.BufferAttribute(flat.attributes.normal.array.slice(start,start+18),3));part.setAttribute('uv',new THREE.BufferAttribute(flat.attributes.uv.array.slice(uvStart,uvStart+12),2));if(!buckets.has(names[i]))buckets.set(names[i],[]);buckets.get(names[i]).push(part)}flat.dispose();
 }
 const root=new THREE.Group();for(const [name,parts] of buckets){const geom=mergeGeometries(parts);for(const part of parts)part.dispose();root.add(new THREE.Mesh(geom,material(name)))}root.scale.setScalar(scale/16);return root;
}
export async function createTractor(){
 const [body,front,rear]=await Promise.all(['utb_650_body','utb_650_wheel_front','utb_650_wheel_rear'].map(model));
 const rig=new THREE.Group(),oriented=new THREE.Group();oriented.rotation.y=Math.PI;rig.add(oriented);
 let chassis=build(body,2);chassis.position.y=.5;oriented.add(chassis);
 for(const side of [-1,1])for(const [data,x,y,z] of [[front,11.25/16,6.9/16,13.68/16],[rear,14.65/16,12.4/16,-25.2/16]]){let w=build(data,1);w.position.set(side*x,y,z);if(side>0)w.rotation.y=Math.PI;oriented.add(w)}
 return rig;
}
