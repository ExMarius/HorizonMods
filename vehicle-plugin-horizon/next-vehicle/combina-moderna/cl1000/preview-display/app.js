import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {descriptions,makePart,partPose} from './render.js';
const $=s=>document.querySelector(s),host=$('#scene'),renderer=new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.5));renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.12;host.appendChild(renderer.domElement);
const scene=new THREE.Scene();scene.background=new THREE.Color('#e4ebdc');const camera=new THREE.PerspectiveCamera(38,1,.03,200),controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=true;controls.minDistance=1;controls.maxDistance=35;
scene.add(new THREE.HemisphereLight(0xf9fff2,0x8a9d88,2));const light=new THREE.DirectionalLight(0xfff5dd,2.4);light.position.set(-7,12,-9);scene.add(light);
const grid=new THREE.GridHelper(35,35,0xb7cbb1,0xd1dfcd);scene.add(grid);const machine=new THREE.Group();machine.rotation.y=Math.PI;scene.add(machine);
const raycaster=new THREE.Raycaster(),pointer=new THREE.Vector2(),parts=[],byId=new Map(),storageKey='horizon-cl1000-displays-22-v2';let current=null,bones={},center=new THREE.Vector3(0,2,0),answers={};
try{answers=JSON.parse(localStorage.getItem(storageKey)||'{}')||{}}catch{answers={}}
function save(){try{localStorage.setItem(storageKey,JSON.stringify(answers))}catch{}}
function status(id){return answers[id]?.answer||''}
function label(p){return `${String(p.order).padStart(2,'0')} · ${p.id}`}
function report(){const lines=['CL1000 — cele 22 ItemDisplay-uri (model instalat)',''];for(const p of parts){const a=answers[p.id]||{},names={fix:'fix pe combină',heder:'fix pe heder',miscare:'se mișcă separat',nesigur:'nu sunt sigur'};lines.push(`${label(p)} [${p.bone}]: ${names[a.answer]||'nemarcat'}${a.note?' — '+a.note:''}`)}return lines.join('\n')}
function refresh(){
 $('#progress').textContent=`${parts.filter(p=>status(p.id)).length} / ${parts.length} marcate`;
 for(const p of parts){const selected=p===current;p.button.classList.toggle('active',selected);p.button.querySelector('small').textContent=({fix:'fix',heder:'heder',miscare:'mișcare',nesigur:'?', '':'—'})[status(p.id)]||'—';
  p.group.visible=!$('#isolate').checked||!current||selected;
  for(const mesh of p.group.children){mesh.material.emissive.setHex(selected?0x4a5e13:0x000000);mesh.material.emissiveIntensity=selected?.58:0;mesh.material.opacity=current&&!selected&&!$('#isolate').checked?.35:1;mesh.material.transparent=mesh.material.opacity<1;mesh.material.depthWrite=mesh.material.opacity===1;mesh.material.needsUpdate=true}
 }
 const active=!!current;$('#focus').disabled=!active;for(const b of document.querySelectorAll('[data-answer]')){b.disabled=!active;b.classList.toggle('active',active&&status(current.id)===b.dataset.answer)}
 $('#comment').disabled=!active;$('#comment').value=active?(answers[current.id]?.note||''):'';
 $('#current').textContent=active?`${label(current)} · ${current.part.element_count} cuburi`:'Alege unul dintre cele 22 de afișaje.';
 $('#current-detail').textContent=active?`${descriptions[current.bone]||current.bone}. Aceasta este mișcarea programată acum, nu o recomandare.`:'Un afișaj poate conține mai multe bucăți; toate se selectează împreună.';
 $('#selected-badge').textContent=active?`Selectat: ${label(current)} · ${current.part.element_count} cuburi`:'Niciun afișaj selectat';
 $('#report').value=report();applyPoses();
}
function choose(part){current=part;refresh()}
function applyPoses(){const v=id=>Number($('#'+id).value);for(const p of parts){const pose=partPose(p.part,bones,v('header'),v('pipe'),v('reel'),v('wheel'),v('steer'));p.group.position.copy(pose.pivot);p.group.quaternion.copy(pose.rotation);p.group.scale.set(8*1.1/16*(pose.wheel?.82:1),8*1.1/16,8*1.1/16)}}
for(const id of ['header','pipe','reel','wheel','steer'])$('#'+id).addEventListener('input',()=>{$('#'+id+'-val').textContent=$('#'+id).value+'°';applyPoses()});
for(const id of ['isolate'])$('#'+id).addEventListener('change',refresh);
for(const b of document.querySelectorAll('[data-answer]'))b.addEventListener('click',()=>{if(!current)return;answers[current.id]={...answers[current.id],answer:b.dataset.answer};save();refresh()});
$('#comment').addEventListener('input',e=>{if(!current)return;answers[current.id]={...answers[current.id],note:e.target.value};save();$('#report').value=report()});
$('#copy').addEventListener('click',async()=>{const text=report();$('#report').value=text;try{await navigator.clipboard.writeText(text);$('#copy').textContent='Copiat ✓';setTimeout(()=>$('#copy').textContent='Copiază răspunsurile',2000)}catch{$('#report').focus();$('#report').select();$('#copy').textContent='Selectat: copiază manual'}});
$('#download').addEventListener('click',()=>{const url=URL.createObjectURL(new Blob([report()],{type:'text/plain;charset=utf-8'})),a=document.createElement('a');a.href=url;a.download='cl1000-cele-22-afisaje.txt';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)});
$('#clear').addEventListener('click',()=>{if(!confirm('Ștergi toate răspunsurile pentru cele 22 de afișaje?'))return;answers={};save();refresh()});
let start=null;renderer.domElement.addEventListener('pointerdown',e=>{start=[e.clientX,e.clientY]});renderer.domElement.addEventListener('pointerup',e=>{if(!start||Math.hypot(e.clientX-start[0],e.clientY-start[1])>5){start=null;return}start=null;const rect=renderer.domElement.getBoundingClientRect();pointer.set((e.clientX-rect.left)/rect.width*2-1,-((e.clientY-rect.top)/rect.height)*2+1);raycaster.setFromCamera(pointer,camera);const hit=raycaster.intersectObjects(parts.filter(p=>p.group.visible).map(p=>p.group),true)[0];if(hit){let node=hit.object;while(node&&!node.userData.partId)node=node.parent;if(node)choose(byId.get(node.userData.partId))}});
$('#focus').addEventListener('click',()=>{if(!current)return;const box=new THREE.Box3().setFromObject(current.group);if(box.isEmpty())return;const target=box.getCenter(new THREE.Vector3()),size=box.getSize(new THREE.Vector3()),distance=Math.max(1.5,size.length()*2.6),direction=camera.position.clone().sub(controls.target).normalize();controls.target.copy(target);camera.position.copy(target).addScaledVector(direction,distance);controls.update()});
function view(name){const offsets={iso:[7,5,8],front:[0,4,11],side:[-11,4,0],rear:[0,5,-11]};camera.position.copy(center).add(new THREE.Vector3(...offsets[name]));controls.target.copy(center);controls.update()}for(const b of document.querySelectorAll('[data-view]'))b.addEventListener('click',()=>view(b.dataset.view));
new ResizeObserver(()=>{const w=host.clientWidth,h=host.clientHeight;if(w&&h){camera.aspect=w/h;camera.updateProjectionMatrix();renderer.setSize(w,h,false)}}).observe(host);
async function getJson(url){const r=await fetch(url);if(!r.ok)throw Error('Nu se poate încărca '+url);return r.json()}
async function load(){try{
 const manifest=await getJson('/manifest.json');if(manifest.parts.length!==22)throw Error('Manifestul nu mai conține 22 afișaje; preview-ul trebuie actualizat.');bones=Object.fromEntries(manifest.bones.map(b=>[b.name,b]));
 const loader=new THREE.TextureLoader();const entries=await Promise.all([0,1,6,7,8,9].map(async i=>{try{const texture=await loader.loadAsync('/textures/t'+i+'.png');texture.colorSpace=THREE.SRGBColorSpace;texture.magFilter=THREE.NearestFilter;texture.minFilter=THREE.NearestFilter;return ['vehicle:item/combina/cereale/t'+i,texture]}catch(e){if(i<2)throw e;return null}}));const textures=Object.fromEntries(entries.filter(Boolean));
 const models=await Promise.all(manifest.parts.map(p=>getJson('/models/'+p.item_model.split(':')[1]+'.json')));
 for(let i=0;i<manifest.parts.length;i++){const part=manifest.parts[i],id=part.item_model.split(':')[1].replace('combina_cereale_',''),group=makePart(models[i],textures);group.userData.partId=id;machine.add(group);
  const p={id,order:i+1,bone:part.bone,part,group};parts.push(p);byId.set(id,p);const button=document.createElement('button');button.className='part-row';button.innerHTML=`<b>${String(i+1).padStart(2,'0')}</b><span class="title">Afișaj ${id}</span><small>—</small>`;button.title=descriptions[part.bone]||part.bone;button.addEventListener('click',()=>choose(p));p.button=button;$('#part-list').appendChild(button)}
 applyPoses();machine.updateMatrixWorld(true);const box=new THREE.Box3().setFromObject(machine);if(box.isEmpty())throw Error('Geometria este goală');center=box.getCenter(new THREE.Vector3());grid.position.y=box.min.y-.04;view('iso');refresh();$('#loading').hidden=true;
 }catch(error){console.error(error);$('#loading').textContent='Nu am putut încărca modelul: '+error.message}}
load();function animate(){requestAnimationFrame(animate);controls.update();renderer.render(scene,camera)}animate();
