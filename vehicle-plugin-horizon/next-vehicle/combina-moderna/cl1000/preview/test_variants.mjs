import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as THREE from '../../../vizualizator-glb/node_modules/three/build/three.module.js';
import {loadBlockbench} from '../../../vizualizator-glb/bbmodel.js';
import {createDesignVariants} from './variants.js';

// Headless structural test of the real source hierarchy, with a tiny mock atlas.
// This is not a browser screenshot or Minecraft rendering test.
THREE.TextureLoader.prototype.loadAsync=async()=>{const t=new THREE.Texture();t.image={width:2,height:1};return t};
globalThis.document={createElement(name){assert.equal(name,'canvas');return {
 width:0,height:0,getContext(){return {drawImage(){},getImageData(){return {data:new Uint8ClampedArray([203,40,40,255, 55,55,55,255])}},putImageData(){}}}
}}};
const modelFile=new URL('../../../../../downloads/glb-imports/cb7869cfffcd6e70/model.bbmodel', import.meta.url);
const data=JSON.parse(fs.readFileSync(modelFile));
const model=(await loadBlockbench(data)).scene;
const header=new THREE.Group();model.add(header);
const originals=[];model.traverse(x=>{if(x.isMesh&&x.userData.blockbenchElementId)originals.push(x)});
assert.equal(new Set(originals.map(o=>o.userData.blockbenchElementId)).size,453);
const existing=originals.map(o=>o.material);
const variants=createDesignVariants(THREE,model,header);
for(const id of ['clasic','agrar','industrial']){
 assert(variants.select(id));
 assert.equal(model.getObjectByName('propunere_'+id).visible,true);
 for(const other of ['clasic','agrar','industrial'].filter(x=>x!==id))assert.equal(model.getObjectByName('propunere_'+other).visible,false);
 assert.equal(header.getObjectByName('protectie_heder_'+id).visible,true);
}
variants.select('original');
for(let i=0;i<originals.length;i++)assert.equal(originals[i].material,existing[i]);
assert.throws(()=>variants.select('nope'));
console.log('PASS: 453 source parts; 3 selectable 3D variants; original restored; header accessories follow header pivot.');
