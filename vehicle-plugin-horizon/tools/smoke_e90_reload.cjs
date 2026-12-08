// Technical persistence check on disposable Paper only; no visual validation.
const mineflayer=require('mineflayer');
const bot=mineflayer.createBot({host:'127.0.0.1',port:25568,username:'HorizonBot',version:'1.21.4',auth:'offline'});
let done=false;
const timeout=setTimeout(()=>finish(false,'persisted E90 not rendered after chunk load'),45000);
function finish(ok,msg){if(done)return;done=true;clearTimeout(timeout);clearInterval(check);console[ok?'log':'error'](msg);bot.quit();if(!ok)process.exitCode=1}
bot.on('error',e=>finish(false,e.message));
bot.on('kicked',reason=>finish(false,'kicked '+String(reason)));
bot.on('end',()=>{if(!done)finish(false,'disconnected')});
const check=setInterval(()=>{const entities=Object.values(bot.entities);if(entities.some(e=>e.name==='interaction')&&entities.filter(e=>e.name==='item_display').length>=69)finish(true,'Persisted E90 loaded after player joined; no visual assertion.');},500);
