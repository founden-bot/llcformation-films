// node render.mjs TX FL ...        frames for each film; node render.mjs look TX 2,9,20   a few stills; node render.mjs thumb TX
import { chromium } from "../ff/node_modules/playwright-core/index.mjs"; import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import os from "node:os";
const D=path.dirname(new URL(import.meta.url).pathname),FPS=30;let A=process.argv.slice(2);
const srv=http.createServer((q,r)=>{const f=path.join(D,decodeURIComponent(q.url.split("?")[0]));if(!f.startsWith(D)||!fs.existsSync(f)||!fs.statSync(f).isFile()){r.writeHead(404);return r.end()}r.writeHead(200,{"content-type":({".html":"text/html",".json":"application/json",".svg":"image/svg+xml",".jpg":"image/jpeg",".woff2":"font/woff2"})[path.extname(f)]||"text/plain"});fs.createReadStream(f).pipe(r)}).listen(0,"127.0.0.1");
await new Promise(r=>srv.on("listening",r));
const b=await chromium.launch({executablePath:process.env.CHROME||os.homedir()+"/Library/Caches/ms-playwright/chromium_headless_shell-1260/chrome-headless-shell-mac-arm64/chrome-headless-shell",args:["--no-sandbox","--disable-gpu","--in-process-gpu","--use-angle=swiftshader"]});
const p=await b.newPage({viewport:{width:1920,height:1080}});await p.goto(`http://127.0.0.1:${srv.address().port}/index.html`);
const load=c=>p.evaluate(f=>window.boot(f),JSON.parse(fs.readFileSync(`${D}/films/${c}.json`)));
if(A[0]==="looks"){for(const q of A.slice(1)){const [c,ts]=q.split(":");const total=await load(c);for(const t of ts.split(",").map(Number)){await p.evaluate(x=>seek(x),t<0?total+t:t);await p.screenshot({path:`${D}/look_${c}_${t}.jpg`,type:"jpeg",quality:80})}}}
else if(A[0]==="look"){const total=await load(A[1]);for(const t of A[2].split(",").map(Number)){await p.evaluate(x=>seek(x),t<0?total+t:t);await p.screenshot({path:`${D}/look_${A[1]}_${t}.jpg`,type:"jpeg",quality:80})}}
else if(A[0]==="thumb"){for(const c of A.slice(1)){await load(c);const F=JSON.parse(fs.readFileSync(`${D}/films/${c}.json`));await p.evaluate(()=>thumb());await p.screenshot({path:`${D}/thumbs/${c}.png`})}}
else for(const c of A){const t0=Date.now(),dir=`${D}/frames/${c}`;fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});const total=await load(c),N=Math.floor(total*FPS);
 const keys=await p.evaluate(([N,F])=>Array.from({length:N},(_,i)=>keyOf(i/F)),[N,FPS]);const runs=[];keys.forEach((k,i)=>{if(!i||k!==keys[i-1])runs.push([i,1]);else runs.at(-1)[1]++});
 for(const [i] of runs){await p.evaluate(x=>seek(x),i/FPS);await p.screenshot({path:`${dir}/${String(i).padStart(5,"0")}.jpg`,type:"jpeg",quality:92})}
 fs.writeFileSync(`${dir}/frames.txt`,runs.map(([i,n])=>`file '${String(i).padStart(5,"0")}.jpg'\nduration ${(n/FPS).toFixed(5)}`).join("\n")+`\nfile '${String(runs.at(-1)[0]).padStart(5,"0")}.jpg'\n`);console.log(c,runs.length,"frames,",((Date.now()-t0)/1000).toFixed(0)+"s")}
await b.close();srv.close();
