const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
const dist=process.argv[2],base='http://127.0.0.1:8765';
(async()=>{const b=await chromium.launch();const p=await b.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
const dirs=['',...fs.readdirSync(dist).filter(d=>fs.statSync(path.join(dist,d)).isDirectory())];
for(const d of dirs){await p.goto(base+'/'+(d?d+'/':''),{waitUntil:'networkidle'});const h='<!DOCTYPE html>\n'+await p.evaluate(()=>document.documentElement.outerHTML);fs.writeFileSync(path.join(dist,d,'index.html'),h.replace(/\r\n/g,'\n'));console.log(d||'home',await p.title())}
console.log('errs',errs);await b.close()})();
