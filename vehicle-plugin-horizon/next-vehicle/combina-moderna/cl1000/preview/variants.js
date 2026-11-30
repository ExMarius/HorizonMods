// Three editable-in-the-viewer 3D design studies built ON the existing CL1000.
// These are non-destructive scene variants, not game exports or screenshots.
export function createDesignVariants(THREE, model, header) {
 const descriptions={original:'Modelul sursă CL1000, fără adaosurile propunerilor.',
  clasic:'Roșu clasic, cu contur crem și benă cu bordură joasă.',
  agrar:'Verde și crem, cu extensie de buncăr și protecții laterale la heder.',
  industrial:'Auriu și grafit, cu extensie de buncăr și apărători la heder.'};
 const specs={clasic:{paint:[189,38,38],trim:0xe3d6b4,rim:2,guards:false},
  agrar:{paint:[60,135,75],trim:0xe4e2ce,rim:7,guards:true},
  industrial:{paint:[215,155,35],trim:0x343a36,rim:5,guards:true}};
 const meshes=[];model.traverse(o=>{if(o.isMesh && o.userData.blockbenchElementId)meshes.push({mesh:o,original:o.material})});
 const maps=new Map(),materials=new Map();
 function recolor(texture,color,key){
  if(!texture?.image)return texture;
  const id=texture.uuid+key;if(maps.has(id))return maps.get(id);
  const image=texture.image,canvas=document.createElement('canvas');canvas.width=image.width;canvas.height=image.height;
  const ctx=canvas.getContext('2d');ctx.drawImage(image,0,0);const pixels=ctx.getImageData(0,0,canvas.width,canvas.height),d=pixels.data;
  for(let i=0;i<d.length;i+=4){const r=d[i],g=d[i+1],b=d[i+2];
   // Keep glass, wheels, metal, logos and transparency untouched.
   if(d[i+3] && r>65 && r>g*1.6 && r>b*1.6){const shade=r/203;d[i]=Math.min(255,color[0]*shade);d[i+1]=Math.min(255,color[1]*shade);d[i+2]=Math.min(255,color[2]*shade)}
  }
  ctx.putImageData(pixels,0,0);const map=new THREE.CanvasTexture(canvas);map.colorSpace=texture.colorSpace;map.magFilter=texture.magFilter;map.minFilter=texture.minFilter;map.wrapS=texture.wrapS;map.wrapT=texture.wrapT;map.flipY=texture.flipY;maps.set(id,map);return map;
 }
 function alternate(original,key){
  if(Array.isArray(original))return original.map(m=>alternate(m,key));
  if(!original?.map)return original;
  const id=original.uuid+key;if(materials.has(id))return materials.get(id);
  const clone=original.clone();clone.map=recolor(original.map,specs[key].paint,key);clone.needsUpdate=true;materials.set(id,clone);return clone;
 }
 function box(parent,size,position,color){const mesh=new THREE.Mesh(new THREE.BoxGeometry(...size),new THREE.MeshStandardMaterial({color,roughness:.82}));mesh.position.set(...position);parent.add(mesh)}
 const additions={};
 for(const [key,s] of Object.entries(specs)){
  const onBody=new THREE.Group(),onHeader=new THREE.Group();onBody.name='propunere_'+key;onHeader.name='protectie_heder_'+key;
  model.add(onBody);header.add(onHeader);
  // The hopper sits on the existing upper rear deck in original model units.
  const h=s.rim;box(onBody,[2,h,46],[-27,90+h/2,46],s.trim);box(onBody,[2,h,46],[27,90+h/2,46],s.trim);
  box(onBody,[56,h,2],[0,90+h/2,69],s.trim);box(onBody,[56,h,2],[0,90+h/2,23],s.trim);
  // Rear panel and matching side detail, placed on the existing rear body.
  box(onBody,[30,2,2],[0,79,121],s.trim);
  if(s.guards){
   // Coordinates relative to the existing header pivot (0,20.8,-28.8).
   for(const side of [-1,1])box(onHeader,[2,10,24],[side*65,0,-41],s.trim);
  } else {
   box(onBody,[30,1,2],[0,80,114],s.trim);
  }
  onBody.visible=false;onHeader.visible=false;additions[key]=[onBody,onHeader];
 }
 function select(key){
  if(key!=='original'&&!specs[key])throw Error('Propunere necunoscută');
  for(const [name,groups] of Object.entries(additions))for(const g of groups)g.visible=name===key;
  for(const {mesh,original} of meshes)mesh.material=key==='original'?original:alternate(original,key);
  return descriptions[key];
 }
 return {select,descriptions};
}
