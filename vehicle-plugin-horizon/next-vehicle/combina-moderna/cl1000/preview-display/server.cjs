const http=require('node:http'), fs=require('node:fs'), path=require('node:path'),{execFile}=require('node:child_process');
const root=__dirname,cl=path.resolve(root,'..'),viewer=path.resolve(root,'../../../vizualizator-glb');
const archive=path.join(cl,process.env.WHEEL_CANDIDATE==='1'?'assets/experimental-new-wheels/cl1000-cereale-parts.zip':'assets/cl1000-cereale-parts.zip'),workspace=path.resolve(cl,'../../../..');
const files={'/':'index.html','/bucati':'folders.html','/folders.html':'folders.html','/folders.js':'folders.js','/displays':'index.html','/index.html':'index.html','/user-model.bbmodel':path.join(workspace,'downloads/CL1000-reasamblat-pe-bucati.bbmodel'),'/bbmodel.js':path.join(viewer,'bbmodel.js'),'/app.js':'app.js','/render.js':'render.js','/style.css':'style.css','/manifest.json':path.join(cl,process.env.WHEEL_CANDIDATE==='1'?'assets/experimental-new-wheels/cl1000-cereale-manifest.json':'assets/cl1000-cereale-manifest.json')};
const mime={'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'text/javascript; charset=utf-8','.json':'application/json; charset=utf-8','.png':'image/png','.bbmodel':'application/json; charset=utf-8'};
http.createServer((req,res)=>{
 if(!['GET','HEAD'].includes(req.method))return res.writeHead(405).end();
 const u=new URL(req.url,'http://preview').pathname;let file,entry;
 if(files[u])file=path.isAbsolute(files[u])?files[u]:path.join(root,files[u]);
 else if(/^\/models\/combina_cereale_\d{4}\.json$/.test(u))entry='assets/vehicle/models/item/'+u.split('/').pop();
 else if(/^\/textures\/t[016789]\.png$/.test(u))entry='assets/vehicle/textures/item/combina/cereale/'+u.split('/').pop();
 else if(/^\/three\/(build|examples\/jsm)\/[\w./-]+\.js$/.test(u)&&!u.includes('..'))file=path.join(viewer,'node_modules/three',u.slice(7));
 else return res.writeHead(404).end('Fișier indisponibil');
 function finish(err,data){if(err)return res.writeHead(404).end('Fișier indisponibil');res.writeHead(200,{'Content-Type':mime[path.extname(u)]||(u==='/'?mime['.html']:'application/octet-stream'),'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}).end(req.method==='HEAD'?undefined:data)}
 if(entry)execFile('unzip',['-p',archive,entry],{encoding:'buffer',maxBuffer:2*1024*1024},finish);else fs.readFile(file,finish);
}).listen(Number(process.env.PORT||4188),'0.0.0.0',()=>console.log('Selectare 22 ItemDisplay CL1000 · port '+(process.env.PORT||4188)));
