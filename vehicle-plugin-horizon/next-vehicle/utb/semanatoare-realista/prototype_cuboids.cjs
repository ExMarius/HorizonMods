// Experimental conversion to cuboids for measurement only. NEVER installs.
// Cylinders, curves and sloping panels are approximations. Text labels omitted.
const fs=require('node:fs'),path=require('node:path'),url=require('node:url'),crypto=require('node:crypto'),zlib=require('node:zlib');
const out=process.argv[2];if(!out)throw Error('Pass a new output path; existing files are never overwritten');if(fs.existsSync(out))throw Error('output exists');
const here=__dirname;
global.document={createElement(tag){if(tag!=='canvas')throw Error('unexpected DOM element');return {width:0,height:0,getContext(){return {fillRect(){},strokeRect(){},fillText(){}}}}}};
const uid=s=>crypto.createHash('sha256').update(s).digest('hex').slice(0,32).replace(/(.{8})(.{4})(.{4})(.{4})(.{12})/,'$1-$2-$3-$4-$5');
function crc32(data){let c=0xffffffff;for(const b of data){c^=b;for(let i=0;i<8;i++)c=(c>>>1)^((c&1)?0xedb88320:0)}return (c^0xffffffff)>>>0}
function png(rgb){function chunk(tag,body){const t=Buffer.from(tag),n=Buffer.alloc(4),crc=Buffer.alloc(4);n.writeUInt32BE(body.length);crc.writeUInt32BE(crc32(Buffer.concat([t,body])));return Buffer.concat([n,t,body,crc])}const ihdr=Buffer.alloc(13);ihdr.writeUInt32BE(1,0);ihdr.writeUInt32BE(1,4);ihdr[8]=8;ihdr[9]=6;return Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',ihdr),chunk('IDAT',zlib.deflateSync(Buffer.from([0,...rgb,255]))),chunk('IEND',Buffer.alloc(0))])}
(async()=>{
 const threePath=path.resolve(here,'../../vizualizator-glb/node_modules/three/build/three.module.js');const threeUrl=url.pathToFileURL(threePath).href;const THREE=await import(threeUrl);
 const source=fs.readFileSync(path.join(here,'model.js'),'utf8').replace("'three'",JSON.stringify(threeUrl));const {createSeeder}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
 const root=createSeeder();root.updateMatrixWorld(true);
 const groups=[],outliner=[],elements=[],textures=[],texMap=new Map(),skipped={};let seq=0;
 const bones={};for(const name of ['cadru_si_buncar','bara_articulata','roata_stanga','roata_dreapta','picior_sprijin']){const object=name==='cadru_si_buncar'?root:root.getObjectByName(name);let origin=name==='cadru_si_buncar'?[0,0,0]:object.position.toArray();let id=uid('g:'+name);groups.push({name,uuid:id,origin,rotation:[0,0,0],visibility:true,export:true});let node={uuid:id,isOpen:true,children:[]};outliner.push(node);bones[name]=node}
 function texture(m){let hex=m.color.getHexString();if(texMap.has(hex))return texMap.get(hex);let i=textures.length;let rgb=[0,2,4].map(n=>parseInt(hex.slice(n,n+2),16));textures.push({name:hex+'.png',id:String(i),uuid:uid('texture:'+hex),width:1,height:1,uv_width:16,uv_height:16,source:'data:image/png;base64,'+png(rgb).toString('base64'),saved:false,internal:true});texMap.set(hex,i);return i}
 function cube(name,bone,center,size,quat,material){if(size.some(v=>v<=0||!Number.isFinite(v)))throw Error('invalid size');let v=new THREE.Euler().setFromQuaternion(quat,'ZYX'),round=n=>Math.round(n*1e6)/1e6;let rot=[v.x,v.y,v.z].map(n=>round(THREE.MathUtils.radToDeg(n)));let xyz=center.toArray();let id=uid('e:'+seq++);let ti=texture(material);let e={name,uuid:id,type:'cube',from:xyz.map((v,i)=>v-size[i]/2),to:xyz.map((v,i)=>v+size[i]/2),origin:xyz,rotation:rot,faces:Object.fromEntries(['north','south','east','west','up','down'].map(f=>[f,{uv:[0,0,16,16],texture:ti}])),visibility:true,export:true};elements.push(e);bones[bone].children.push(id)}
 root.traverse(o=>{if(!o.isMesh)return;let bone='cadru_si_buncar';for(let a=o.parent;a&&a!==root;a=a.parent)if(bones[a.name]){bone=a.name;break}const g=o.geometry,m=o.material;
  if(m.map){skipped.textured=(skipped.textured||0)+1;return}
  const pos=new THREE.Vector3(),q=new THREE.Quaternion(),scale=new THREE.Vector3();o.matrixWorld.decompose(pos,q,scale);if(scale.distanceTo(new THREE.Vector3(1,1,1))>1e-5)throw Error('non-unit scale');
  function piece(center,size,rotation=q){cube(o.name,bone,center,size,rotation,m)}
  if(g.type==='BoxGeometry'){piece(pos,[g.parameters.width,g.parameters.height,g.parameters.depth]);return}
  if(g.type==='CylinderGeometry'){
   let {radiusTop,radiusBottom,height}=g.parameters;if(radiusTop!==radiusBottom)throw Error('taper cylinder unsupported');let r=radiusTop,n=16;
   // Inscribed strips: deterministic but faceted; visible difference is measured later.
   for(let i=0;i<n;i++){let lo=-r+2*r*i/n,hi=-r+2*r*(i+1)/n;let z=Math.sqrt(Math.max(0,r*r-Math.max(lo*lo,hi*hi)));if(z<1e-5)continue;let center=new THREE.Vector3((lo+hi)/2,0,0).applyQuaternion(q).add(pos);piece(center,[hi-lo,height,2*z]);}return;
  }
  if(g.type==='TubeGeometry'){
   let p=g.parameters.path,n=g.parameters.tubularSegments;for(let i=0;i<n;i++){let a=p.getPointAt(i/n).applyMatrix4(o.matrixWorld),b=p.getPointAt((i+1)/n).applyMatrix4(o.matrixWorld);let delta=b.clone().sub(a),len=delta.length();if(len<1e-7)continue;let mid=a.clone().add(b).multiplyScalar(.5),rot=new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,1,0),delta.normalize());piece(mid,[g.parameters.radius*1.6,len,g.parameters.radius*1.6],rot)}return;
  }
  if(g.type==='BufferGeometry'){
   let attr=g.attributes.position,vs=[];for(let i=0;i<attr.count;i++)vs.push(new THREE.Vector3().fromBufferAttribute(attr,i).applyMatrix4(o.matrixWorld));if(vs.length!==4)throw Error('unsupported panel');let minY=Math.min(...vs.map(v=>v.y)),maxY=Math.max(...vs.map(v=>v.y)),n=24;
   for(let i=0;i<n;i++){let low=minY+(maxY-minY)*i/n,high=minY+(maxY-minY)*(i+1)/n,y=(low+high)/2,ints=[];for(let j=0;j<4;j++){let a=vs[j],b=vs[(j+1)%4];if((a.y<=y&&b.y>=y)||(b.y<=y&&a.y>=y)){if(Math.abs(a.y-b.y)>1e-8)ints.push(a.clone().lerp(b,(y-a.y)/(b.y-a.y)))}}if(ints.length!==2)throw Error('panel slice failed');let a=ints[0],b=ints[1];piece(a.clone().add(b).multiplyScalar(.5),[Math.max(.18,Math.abs(a.x-b.x)),high-low+.001,Math.max(.18,Math.abs(a.z-b.z))],new THREE.Quaternion())}return;
  }
  skipped[g.type]=(skipped[g.type]||0)+1;
 });
 let model={meta:{format_version:'5.0',model_format:'free',box_uv:false},name:'SUP cuboid approximation - experimental',resolution:{width:16,height:16},elements,groups,outliner,textures};fs.writeFileSync(out,JSON.stringify(model)+'\n',{flag:'wx'});console.log(JSON.stringify({output:out,elements:elements.length,skipped,warning:'Approximation; labels omitted; not client validated'},null,2));
})().catch(e=>{console.error(e);process.exitCode=1});
