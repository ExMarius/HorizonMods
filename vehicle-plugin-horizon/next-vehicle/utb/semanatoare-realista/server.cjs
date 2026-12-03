const http=require('node:http'),fs=require('node:fs'),path=require('node:path');
const root=__dirname,utb=path.resolve(root,'..'),viewer=path.resolve(root,'../../vizualizator-glb'),vehicles=path.resolve(root,'../../combina-moderna/cl1000/preview');
http.createServer((req,res)=>{const u=new URL(req.url,'http://preview').pathname;let file;
 if(u==='/'||u==='/index.html')file=path.join(root,'index.html');
 else if(['/app.js','/model.js','/style.css','/semanatoare-horizon.bbmodel','/tractor.js','/hitch.mjs'].includes(u))file=path.join(root,u.slice(1));
 else if(u==='/bbmodel.js')file=path.join(viewer,'bbmodel.js');
 else if(/^\/vehicle-model\/(utb_650_body|utb_650_wheel_front|utb_650_wheel_rear)\.json$/.test(u))file=path.join(utb,'assets',u.split('/').pop());
 else if(/^\/utb-textures\/[\w-]+\.png$/.test(u))file=path.join(utb,'assets/textures',u.split('/').pop());
 else if(/^\/three\/(build|examples\/jsm)\/[\w./-]+\.js$/.test(u)&&!u.includes('..'))file=path.join(viewer,'node_modules/three',u.slice(7));
 else return res.writeHead(404).end('Not found');fs.readFile(file,(err,data)=>{if(err)return res.writeHead(404).end('Not found');const type={'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'text/javascript; charset=utf-8','.mjs':'text/javascript; charset=utf-8','.json':'application/json','.bbmodel':'application/json','.png':'image/png'}[path.extname(file)]||'application/octet-stream';res.writeHead(200,{'Content-Type':type,'Cache-Control':'no-store'}).end(req.method==='HEAD'?undefined:data)})
}).listen(Number(process.env.PORT||4188),'0.0.0.0',()=>console.log('Preview semănătoare · port 4188'));
