// Audit the actual preview meshes without replacing the installed server model.
// The current Minecraft exporter accepts only cuboids, not arbitrary meshes.
const fs=require('node:fs'),path=require('node:path'),url=require('node:url');
const here=__dirname;
global.document={createElement(tag){
 if(tag!=='canvas')throw Error('unexpected DOM element '+tag);
 return {width:0,height:0,getContext(){return {fillRect(){},strokeRect(){},fillText(){}}}};
}};
(async()=>{
 const three=path.resolve(here,'../../vizualizator-glb/node_modules/three/build/three.module.js');
 const source=fs.readFileSync(path.join(here,'model.js'),'utf8').replace("'three'",JSON.stringify(url.pathToFileURL(three).href));
 const module=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
 const root=module.createSeeder();root.updateMatrixWorld(true);
 let counts={},triangles=0, meshes=0, components={};
 root.traverse(o=>{if(!o.isMesh)return;meshes++;const g=o.geometry;counts[g.type]=(counts[g.type]||0)+1;triangles+=(g.index?g.index.count:g.attributes.position.count)/3;const key=o.name||'(unnamed)';components[key]=(components[key]||0)+1;});
 const output={meshes,triangles,geometry:counts,components};console.log(JSON.stringify(output,null,2));
 if(!counts.BoxGeometry||!counts.CylinderGeometry||!counts.TubeGeometry||!counts.BufferGeometry)throw Error('Missing expected geometry');
 const drawbar=root.getObjectByName('bara_articulata');
 if(!drawbar||!root.getObjectByName('roata_stanga')||!root.getObjectByName('roata_dreapta'))throw Error('Missing articulated components');
 const ring=drawbar.children.filter(o=>o.name.startsWith('inel '));
 if(ring.length!==4||drawbar.children.some(o=>o.name==='ochi cupla'))throw Error('The hitch must have a genuine open eye');
 for(const mesh of ring){let box=mesh.geometry.boundingBox;if(!box){mesh.geometry.computeBoundingBox();box=mesh.geometry.boundingBox}box=box.clone().applyMatrix4(mesh.matrix);if(box.min.x<0&&box.max.x>0&&box.min.z< -18.6&&box.max.z> -18.6)throw Error('Hitch eye centre is obstructed')}
 if(root.children.some(o=>o.name==='placuta horizon'))throw Error('Unwanted branding');
})().catch(e=>{console.error(e);process.exitCode=1});
