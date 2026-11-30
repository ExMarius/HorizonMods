// Integration test against the running preview. It checks all 22 exported
// models/UVs and pose calculations, not the final browser/Minecraft pixels.
import assert from 'node:assert/strict';
import * as THREE from 'three';
import {makePart,partPose,descriptions} from './render.js';
const base=process.env.PREVIEW_URL||'http://127.0.0.1:4188';
const get=async path=>{const r=await fetch(base+path);assert.equal(r.status,200,path);return r.json()};
const rootPage=await (await fetch(base+'/')).text();assert.ok(rootPage.includes('Cele 22 de afișaje'));
const userModel=await get('/user-model.bbmodel');assert.equal(userModel.elements.length,453);assert.equal(userModel.outliner.length,9);
const manifest=await get('/manifest.json'),bones=Object.fromEntries(manifest.bones.map(x=>[x.name,x]));
assert.equal(manifest.parts.length,22);const cuboids=manifest.parts.reduce((n,p)=>n+p.element_count,0);assert.ok([453,461].includes(cuboids));
const textures=Object.fromEntries([0,1,6,7,8,9].map(i=>['vehicle:item/combina/cereale/t'+i,new THREE.Texture()]));
let faces=0;
for(const part of manifest.parts){
 const name=part.item_model.split(':')[1],model=await get('/models/'+name+'.json');assert.equal(model.elements.length,part.element_count);assert.ok(descriptions[part.bone],part.bone);
 const mesh=makePart(model,textures);let count=0;mesh.traverse(o=>{if(o.isMesh){count+=o.geometry.attributes.position.count;for(const value of o.geometry.attributes.position.array)assert.ok(Number.isFinite(value));for(const value of o.geometry.attributes.uv.array)assert.ok(Number.isFinite(value));}});
 const expected=model.elements.reduce((n,e)=>n+Object.keys(e.faces).length*6,0);assert.equal(count,expected,name);faces+=count/6;
 const a=partPose(part,bones,0,0,0,0,0),b=partPose(part,bones,-16,90,100,120,25);
 for(const value of [...a.pivot.toArray(),...a.rotation.toArray(),...b.pivot.toArray(),...b.rotation.toArray()])assert.ok(Number.isFinite(value));
 if(['body','seat_driver'].includes(part.bone)){assert.ok(a.pivot.distanceTo(b.pivot)<1e-9);assert.ok(a.rotation.angleTo(b.rotation)<1e-7)}
 if(part.bone==='reel')assert.ok(a.rotation.angleTo(b.rotation)>.1);
 if(part.bone==='unloading_auger')assert.ok(a.rotation.angleTo(b.rotation)>.1);
}
for(const url of ['/','/folders.js','/bbmodel.js','/app.js','/render.js','/style.css','/textures/t0.png','/textures/t1.png','/three/build/three.module.js','/three/examples/jsm/controls/OrbitControls.js'])assert.equal((await fetch(base+url)).status,200,url);
assert.equal((await fetch(base+'/models/../../server.cjs')).status,404);
console.log(`OK: 22 displays, ${cuboids} cuboids, ${faces} faces; all assets and poses checked.`);
