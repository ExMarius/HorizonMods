// Protocol test only; visual fidelity and third-party protection remain unverified.
const mineflayer=require('mineflayer')
const bot=mineflayer.createBot({host:'127.0.0.1',port:25568,username:'HorizonBot',version:'1.21.4',auth:'offline'})
const wait=ms=>new Promise(r=>setTimeout(r,ms));let done=false,messages=[], planted=0
const timer=setTimeout(()=>fail('timeout: '+messages.slice(-15).join(' | ')),110000)
function fail(s){if(done)return;done=true;clearTimeout(timer);console.error('FAIL: '+s);bot.quit();process.exitCode=1}
function check(ok,msg){if(!ok)throw Error(msg+'; messages='+messages.slice(-15).join(' | '))}
bot.on('error',e=>fail(e.message));bot.on('kicked',r=>fail('kicked '+r));bot.on('end',()=>{if(!done)fail('disconnected')});bot.on('messagestr',s=>messages.push(s))
bot.on('blockUpdate',(a,b)=>{if(a&&b&&a.name==='air'&&b.name==='carrots')planted++})
async function run(){
 await wait(2000);bot.chat('/gamerule randomTickSpeed 0');await wait(500);bot.chat('/fill ~-15 ~ ~-15 ~15 ~5 ~70 air');await wait(1200)
 bot.chat('/fill ~-15 ~-1 ~-15 ~15 ~-1 ~70 farmland[moisture=7]');await wait(1200)
 bot.chat('/tp @s ~ ~ ~ 0 0');await wait(1000);bot.chat('/vehicle spawn utb_650');await wait(2500)
 const tractor=Object.values(bot.entities).find(e=>e.name==='interaction');check(tractor,'no tractor')
 bot.chat('/tp @s ~ ~ ~-3');await wait(1000);const displaysBefore=Object.values(bot.entities).filter(e=>e.name==='item_display').length;bot.chat('/vehicle spawn semanatoare_sup');await wait(2500)
 const displaysAfter=Object.values(bot.entities).filter(e=>e.name==='item_display').length;check(displaysAfter-displaysBefore===5,'seeder did not spawn exactly five item displays: '+(displaysAfter-displaysBefore))
 const seeder=Object.values(bot.entities).find(e=>e.name==='interaction'&&e.id!==tractor.id);check(seeder,'no seeder')
 bot.chat('/give @s minecraft:carrot 64');await wait(800)
 const opened=new Promise(r=>bot.once('windowOpen',r));bot.activateEntity(seeder);const window=await opened;await wait(500)
 const slot=window.slots.findIndex((x,i)=>i>=window.inventoryStart && x && x.name==='carrot');check(slot>=0,'missing carrots')
 await bot.clickWindow(slot,0,0);await bot.clickWindow(0,0,0);await wait(500);check(window.slots[0]?.name==='carrot','failed to load carrots');bot.closeWindow(window)
 bot.chat('/vehicle cupleaza_semanatoare');await wait(1500);check(messages.some(s=>s.includes('Semănătoare cuplată')),'not coupled')
 bot.chat('/tp @s ~ ~ ~3');await wait(800);bot.activateEntity(tractor);await wait(2000);check(bot.vehicle,'not mounted');check(planted===0,'planted while stationary')
 const start=tractor.position.clone(),seederStart=seeder.position.clone();const drive=setInterval(()=>bot._client.write('player_input',{inputs:{forward:true}}),50)
 await wait(2500);clearInterval(drive);bot._client.write('player_input',{inputs:{}});await wait(1200)
 console.log('DIAGNOSTIC',JSON.stringify({start,tractor:tractor.position,seederStart,seeder:seeder.position,planted,nearby:bot.findBlocks({matching:b=>['farmland','dirt','carrots'].includes(b.name),maxDistance:15,count:1000}).reduce((a,p)=>{const n=bot.blockAt(p)?.name;a[n]=(a[n]||0)+1;return a},{})}));
 check(tractor.position.distanceTo(start)>.3,'tractor did not move');check(seeder.position.distanceTo(seederStart)>.15,'seeder did not follow');check(planted>0,'no carrots planted')
 // Construct a broad one-block step ahead of the stopped tractor.
 const x=Math.floor(tractor.position.x), y=Math.floor(tractor.position.y+.25), z=Math.floor(tractor.position.z)+6
 bot.chat(`/fill ${x-4} ${y-1} ${z-12} ${x+4} ${y-1} ${z+35} minecraft:dirt`);await wait(1200)
 bot.chat(`/fill ${x-4} ${y} ${z} ${x+4} ${y} ${z+35} minecraft:stone`);await wait(1500)
 const initialY=seeder.position.y;let maxY=initialY,maxGap=0
 const ascent=setInterval(()=>{bot._client.write('player_input',{inputs:{forward:true}});maxY=Math.max(maxY,seeder.position.y);maxGap=Math.max(maxGap,seeder.position.distanceTo(tractor.position))},50)
 await wait(5000);clearInterval(ascent);bot._client.write('player_input',{inputs:{}});await wait(1200)
 console.log('STEP DIAGNOSTIC',JSON.stringify({initialY,maxY,maxGap,tractor:tractor.position,seeder:seeder.position}))
 check(maxY>initialY+.7,'seeder did not climb step');check(maxGap<7.5,'seeder separated while climbing')
 let minY=seeder.position.y, descentGap=0
 const descent=setInterval(()=>{bot._client.write('player_input',{inputs:{forward:true}});minY=Math.min(minY,seeder.position.y);descentGap=Math.max(descentGap,seeder.position.distanceTo(tractor.position))},50)
 await wait(5000);clearInterval(descent);bot._client.write('player_input',{inputs:{}});await wait(1000)
 console.log('DESCENT DIAGNOSTIC',JSON.stringify({minY,descentGap,tractor:tractor.position,seeder:seeder.position}))
 check(minY<maxY-.7,'seeder did not descend step');check(descentGap<7.5,'seeder separated while descending')
 const tractorYaw=tractor.yaw,seederYaw=seeder.yaw;let turnGap=0
 const turn=setInterval(()=>{bot._client.write('player_input',{inputs:{forward:true,left:true}});turnGap=Math.max(turnGap,seeder.position.distanceTo(tractor.position))},50)
 await wait(2500);clearInterval(turn);bot._client.write('player_input',{inputs:{}});await wait(1000)
 const delta=(a,b)=>Math.abs(Math.atan2(Math.sin(a-b),Math.cos(a-b)))
 console.log('TURN DIAGNOSTIC',JSON.stringify({tractorDelta:delta(tractor.yaw,tractorYaw),seederDelta:delta(seeder.yaw,seederYaw),turnGap}))
 check(delta(tractor.yaw,tractorYaw)>.01 && delta(seeder.yaw,seederYaw)>.01,'tractor or seeder did not turn');check(turnGap<7.5,'seeder separated on turn')
 bot.chat('/vehicle save');await wait(1000);done=true;clearTimeout(timer);console.log('Seeder inventory, coupling, towing, carrot planting, step and turn exercised; rendering and protections not tested.');bot.quit()
}
bot.once('spawn',()=>run().catch(e=>fail(e.stack||e.message)))
