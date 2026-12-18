// Real browser acceptance of the local preview. No dependencies/downloads, no live site.
import assert from 'node:assert/strict';
import {spawn,spawnSync} from 'node:child_process';
import {createServer} from 'node:http';
import {mkdtemp,readFile,readdir,rm} from 'node:fs/promises';
import {existsSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join,relative,sep} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';

const root=fileURLToPath(new URL('../',import.meta.url));
const preview=join(root,'.registry-explorer-preview','dist');
const publicDist=join(root,'dist');
const candidates=process.env.CHROME_BIN?[process.env.CHROME_BIN]:
 ['/usr/bin/google-chrome','/usr/bin/google-chrome-stable','/usr/bin/chromium','/usr/bin/chromium-browser'];
const executable=candidates.find(x=>existsSync(x));
assert.ok(executable,'Installed Chrome/Chromium required; no download fallback');
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function inventory(dir){
 const found=[];
 async function walk(path){
  for(const entry of await readdir(path,{withFileTypes:true})){
   const full=join(path,entry.name);
   if(entry.isDirectory())await walk(full);
   else{assert.ok(entry.isFile(),'Non-regular preview entry');found.push([relative(dir,full).split(sep).join('/'),createHash('sha256').update(await readFile(full)).digest('hex')]);}
  }
 }
 await walk(dir);return found.sort((a,b)=>a[0].localeCompare(b[0]));
}
const publicBefore=await inventory(publicDist);
const built=spawnSync(process.execPath,['scripts/preview_registry_explorer.mjs'],{cwd:root,encoding:'utf8',timeout:90000});
assert.equal(built.status,0,built.stderr||'Preview refused');
const files=new Map(await inventory(preview));
const htmlRoutes=[...files.keys()].filter(x=>x.endsWith('index.html')).map(x=>'/'+x.slice(0,-'index.html'.length));
assert.equal(htmlRoutes.length,13);
const mime={'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'text/javascript; charset=utf-8','.txt':'text/plain; charset=utf-8'};
const server=createServer(async(req,res)=>{
 try{
  const path=new URL(req.url,'http://127.0.0.1').pathname;
  const name=path.endsWith('/')?path.slice(1)+'index.html':path.slice(1);
  if(!['GET','HEAD'].includes(req.method)||!files.has(name)){res.writeHead(404,{'Content-Type':'text/plain','Cache-Control':'no-store'});res.end('Not found');return;}
  const bytes=await readFile(join(preview,name));
  const ext=name.slice(name.lastIndexOf('.'));
  res.writeHead(200,{'Content-Type':mime[ext]||'application/octet-stream','Cache-Control':'no-store','Content-Length':bytes.length,'X-Content-Type-Options':'nosniff'});
  res.end(req.method==='HEAD'?undefined:bytes);
 }catch{res.writeHead(500);res.end('Local preview error');}
});
await new Promise((resolve,reject)=>{server.once('error',reject);server.listen(0,'127.0.0.1',resolve);});
const origin='http://127.0.0.1:'+server.address().port;
const temp=await mkdtemp(join(tmpdir(),'wam-explorer-browser-'));
let chrome;
const checks=[];
const pending=new Map(),errors=[],external=[];
let buffer=Buffer.alloc(0),counter=0,sessionId;
function check(name,condition){assert.ok(condition,name);checks.push(name);console.log('PASS browser: '+name);}
function failPending(error){for(const p of pending.values()){clearTimeout(p.timer);p.reject(error);}pending.clear();}
function call(method,params={},session=sessionId){
 return new Promise((resolve,reject)=>{
  const id=++counter;const message={id,method,params};
  if(session)message.sessionId=session;
  const timer=setTimeout(()=>{pending.delete(id);reject(Error('CDP timeout: '+method));},12000);
  pending.set(id,{resolve,reject,timer});
  chrome.stdio[3].write(JSON.stringify(message)+'\0',err=>{if(err){clearTimeout(timer);pending.delete(id);reject(err);}});
 });
}
async function value(expression){
 const r=await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
 if(r.exceptionDetails)throw Error('Browser evaluation failed: '+expression.slice(0,100));
 return r.result.value;
}
async function wait(expression,reason,timeout=6500){
 const until=Date.now()+timeout;
 while(Date.now()<until){if(await value(expression))return;await sleep(75);}
 throw Error('Browser readiness: '+reason);
}
async function go(path,normalized=path){
 const expected=origin+normalized;
 const r=await call('Page.navigate',{url:origin+path});
 assert.ok(!r.errorText,path+': '+r.errorText);
 await wait('location.href === '+JSON.stringify(expected)+' && document.readyState === "complete"','navigate '+path);
 // Hash targets and page scripts can settle on the next animation frame.
 await value('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))');
}
async function click(selector){
 const pos=await value('(()=>{const e=document.querySelector('+JSON.stringify(selector)+');if(!e)return null;e.scrollIntoView({block:"center",inline:"center",behavior:"instant"});const r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2};})()');
 assert.ok(pos,'Missing target '+selector);
 await call('Input.dispatchMouseEvent',{type:'mousePressed',x:pos.x,y:pos.y,button:'left',clickCount:1});
 await call('Input.dispatchMouseEvent',{type:'mouseReleased',x:pos.x,y:pos.y,button:'left',clickCount:1});
}
async function key(key,code,vk){
 await call('Input.dispatchKeyEvent',{type:'keyDown',key,code,windowsVirtualKeyCode:vk,nativeVirtualKeyCode:vk,...(key==='Enter'?{text:'\r',unmodifiedText:'\r'}:key===' '?{text:' ',unmodifiedText:' '}: {})});
 await call('Input.dispatchKeyEvent',{type:'keyUp',key,code,windowsVirtualKeyCode:vk,nativeVirtualKeyCode:vk});
}
async function input(id,text){
 await value('(()=>{const e=document.getElementById('+JSON.stringify(id)+');e.focus();e.select();return true;})()');
 await call('Input.insertText',{text});
}
async function select(id,v){
 await value('(()=>{const e=document.getElementById('+JSON.stringify(id)+');e.value='+JSON.stringify(v)+';e.dispatchEvent(new Event("change",{bubbles:true}));return true;})()');
}
async function viewport(w,h,mobile){
 await call('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:1,mobile,screenWidth:w,screenHeight:h});
}
const reflow='document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1';
async function layout(name){
 if(!await value(reflow)){
  const detail=await value('({width:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth,wide:[...document.querySelectorAll("body *")].filter(e=>e.getBoundingClientRect().right>innerWidth+2&&e.getBoundingClientRect().width>0).slice(0,8).map(e=>[e.tagName,e.className,e.getBoundingClientRect().width])})');
  throw Error('Page overflow '+name+' '+JSON.stringify(detail));
 }
}
try{
 chrome=spawn(executable,['--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-background-networking','--disable-component-update','--disable-sync','--disable-extensions','--no-first-run','--no-default-browser-check','--metrics-recording-only','--no-proxy-server','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost','--user-data-dir='+temp,'--remote-debugging-pipe','about:blank'],{stdio:['ignore','ignore','pipe','pipe','pipe']});
 chrome.stderr.resume();
 chrome.on('error',failPending);chrome.on('exit',()=>failPending(Error('Browser exited')));
 chrome.stdio[4].on('data',chunk=>{
  buffer=Buffer.concat([buffer,chunk]);
  let end;while((end=buffer.indexOf(0))>=0){
   const raw=buffer.subarray(0,end).toString('utf8');buffer=buffer.subarray(end+1);
   if(!raw)continue;
   const msg=JSON.parse(raw);
   if(msg.id&&pending.has(msg.id)){
    const p=pending.get(msg.id);pending.delete(msg.id);clearTimeout(p.timer);
    if(msg.error)p.reject(Error(msg.error.message));else p.resolve(msg.result??{});
   }else if(msg.method==='Fetch.requestPaused'){
    const u=msg.params.request.url;
    const allowed=u.startsWith(origin+'/');
    if(!allowed)external.push(u);
    call(allowed?'Fetch.continueRequest':'Fetch.failRequest',allowed?{requestId:msg.params.requestId}:{requestId:msg.params.requestId,errorReason:'BlockedByClient'}).catch(e=>errors.push(e.message));
   }else if(msg.method==='Runtime.exceptionThrown'){
    errors.push(msg.params.exceptionDetails.text);
   }else if(msg.method==='Network.requestWillBeSent'){
    const u=msg.params.request.url;if(!u.startsWith(origin+'/')&&!u.startsWith('data:')&&!u.startsWith('about:'))external.push(u);
   }
  }
 });
 const version=await call('Browser.getVersion',{},null);
 console.log('Browser engine: '+version.product+' · '+version.protocolVersion);
 const target=await call('Target.createTarget',{url:'about:blank'},null);
 sessionId=(await call('Target.attachToTarget',{targetId:target.targetId,flatten:true},null)).sessionId;
 await call('Page.enable');await call('Runtime.enable');await call('Network.enable');
 // External navigation never exercised; deny any page http(s) request except
 // this exact loopback origin. Chrome background networking is disabled above,
 // but this is not an OS-level network isolation proof.
 await call('Fetch.enable',{patterns:[{urlPattern:'http://*'},{urlPattern:'https://*'}]});
 for(const [w,h,mobile] of [[1440,900,false],[390,844,true],[320,720,true]]){
  await viewport(w,h,mobile);
  for(const path of htmlRoutes){await go(path);await layout(path+' @'+w);}
  check('13 routes reflow at '+w+'×'+h,true);
 }

 await viewport(1440,900,false);
 await go('/models/');
 check('seven editorial cards, no synthetic candidates',await value('document.querySelectorAll(".model-card:not([hidden])").length===7&&!document.getElementById("catalog").textContent.includes("wam:fixture-")'));
 await key('Tab','Tab',9);
 check('keyboard skip link focus',await value('document.activeElement.classList.contains("skip")'));
 await key('Enter','Enter',13);
 await wait('document.activeElement.id==="content"','skip target focus');
 check('skip link moves focus to main',true);
 await input('search','cosmos');
 await select('scope','core');await select('coverage','detailed');
 await wait('document.querySelectorAll(".model-card:not([hidden])").length===1','combined filters');
 check('combined search/scope/coverage and live count',await value('document.getElementById("result-count").textContent==="1 of 7 records"&&new URLSearchParams(location.search).get("q")==="cosmos"'));
 const query=await value('location.search');
 await click('.model-card:not([hidden]) .detail-link');
 await wait('location.pathname==="/models/cosmos-policy/"&&document.readyState==="complete"','model link');
 check('catalog context carried to exact model',await value('location.search === '+JSON.stringify(query)));
 await click('.back-catalog');
 await wait('location.pathname==="/models/"&&document.getElementById("search")?.value==="cosmos"','return link');
 check('explicit return restores filtered catalog',await value('document.querySelectorAll(".model-card:not([hidden])").length===1'));
 await call('Page.reload');
 await wait('document.readyState==="complete"&&document.getElementById("search")?.value==="cosmos"','reload');
 check('reload restores URL filters',await value('document.querySelectorAll(".model-card:not([hidden])").length===1'));
 await click('.model-card:not([hidden]) .detail-link');
 await wait('location.pathname==="/models/cosmos-policy/"&&document.readyState==="complete"','second model link');
 const history=await call('Page.getNavigationHistory');
 assert.ok(history.currentIndex>0);
 await call('Page.navigateToHistoryEntry',{entryId:history.entries[history.currentIndex-1].id});
 await wait('location.pathname==="/models/"&&document.getElementById("search")?.value==="cosmos"','browser back');
 check('browser back restores filtered state',await value('document.querySelectorAll(".model-card:not([hidden])").length===1'));
 await input('search','zz-no-match');
 await wait('!document.getElementById("no-results").hidden','empty result');
 check('empty result without substitution',await value('document.getElementById("result-count").textContent==="0 of 7 records"'));
 await click('button[type="reset"]');
 await wait('document.getElementById("result-count").textContent==="7 of 7 records"','reset');
 check('reset clears local query',await value('location.search===""'));
 await go('/models/?scope=invalid&coverage=wrong&extra=ignore','/models/');
 await wait('location.search===""','invalid params removed');
 check('invalid filter values safely normalized',await value('document.querySelectorAll(".model-card:not([hidden])").length===7'));

 await viewport(390,844,true);
 await go('/models/cosmos-policy/#profile-libero-predict2');
 await wait('document.getElementById("profile-libero-predict2").open','direct profile fragment');
 check('exact profile fragment reveals native details',await value('document.getElementById("profile-libero-predict2").open&&document.activeElement.tagName==="SUMMARY"'));
 await click('#profile-libero-predict2 > summary');
 check('native summary closes by pointer',await value('!document.getElementById("profile-libero-predict2").open'));
 await value('document.querySelector("#profile-libero-predict2 > summary").focus()');
 await key('Enter','Enter',13);
 await wait('document.getElementById("profile-libero-predict2").open','native keyboard activation');
 check('native summary opens by keyboard',true);
 await click('a[href="#files-libero-predict2"]');
 await wait('document.getElementById("files-libero-predict2").open','nested file fragment');
 check('file evidence reveals all 14 exact references',await value('document.querySelectorAll("#files-libero-predict2 .file-card").length===14'));
 check('READ-01G Cosmos historical length visible with digest closed; cache distinct and two unknown lengths preserved',await value(`(()=>{
  const cards=[...document.querySelectorAll("#files-libero-predict2 .file-card")];
  const field=(c,name)=>[...c.querySelectorAll("dl.facts > dt")].find(e=>e.textContent===name)?.nextElementSibling;
  const find=(path,source)=>cards.filter(c=>c.querySelector("h4").textContent===path&&
    c.querySelector("p").textContent==="https://huggingface.co/nvidia/Cosmos-Policy-LIBERO-Predict2-2B"&&
    field(c,"Source observation")?.textContent.startsWith(source+" · "));
  const cp=find("Cosmos-Policy-LIBERO-Predict2-2B.pt","libero-tree"), cache=find("libero_t5_embeddings.pkl","cache-pointer");
  if(cp.length!==1||cache.length!==1)return false;
  const cl=field(cp[0],"Length evidence"), cd=field(cp[0],"Digest evidence"), ld=field(cache[0],"Length evidence");
  return cl?.getClientRects().length>0&&cl.innerText==="3,913,017,345 B · Historical LFS publisher declaration · Parent-pointer concordance; selected-revision length not established"&&
    cd?.querySelector("details")?.open===false&&cd.innerText.includes("No selected-revision digest")&&
    ld?.getClientRects().length>0&&ld.innerText==="41,957,938 B · LFS publisher declaration · Origin length; selected-revision digest concordant"&&
    field(cache[0],"Digest evidence")?.innerText.includes("Selected revision publisher declaration")&&
    [cp[0],cache[0]].every(c=>c.querySelector(".verification-note")?.innerText==="Not byte-verified. No independently approved expected pin."&&field(c,"Rights scope")?.innerText.endsWith("· Pending"))&&
    cards.filter(c=>field(c,"Length evidence")?.innerText.startsWith("Not established")).length===2;
 })()`));
 await layout('Cosmos expanded file evidence at 390');
 await click('#files-libero-predict2 .file-card a[href="#rights-libero-predict2-cosmos-policy"]');
 await wait('document.getElementById("rights-libero-predict2").open','rights ancestor');
 check('file to exact rights scope and pending decision',await value('location.hash==="#rights-libero-predict2-cosmos-policy"&&document.getElementById("rights-libero-predict2-cosmos-policy").textContent.includes("pending")'));
 await layout('Cosmos expanded rights at 390');
 await go('/models/parvulus/#files-action-only-libero');
 await wait('document.getElementById("files-action-only-libero").open','Parvulus nested fragment');
 check('Parvulus same path different source, no merged records',await value('(()=>{const x=[...document.querySelectorAll("#files-action-only-libero .file-card")].filter(e=>e.querySelector("h4").textContent==="config.json");return x.length===2&&x[0].querySelector("p").textContent!==x[1].querySelector("p").textContent})()'));
 check('READ-01G T5 origin length retains selected digest concordance; seven unknown lengths preserved',await value(`(()=>{
  const cards=[...document.querySelectorAll("#files-action-only-libero .file-card")];
  const field=(c,name)=>[...c.querySelectorAll("dl.facts > dt")].find(e=>e.textContent===name)?.nextElementSibling;
  const t5=cards.filter(c=>c.querySelector("h4").textContent==="model.safetensors"&&
    c.querySelector("p").textContent==="https://huggingface.co/google-t5/t5-small"&&
    field(c,"Source observation")?.textContent.startsWith("t5-pointer · "));
  if(t5.length!==1)return false;
  const len=field(t5[0],"Length evidence");
  const configs=cards.filter(c=>c.querySelector("h4").textContent==="config.json");
  return len?.getClientRects().length>0&&len.innerText==="242,043,056 B · LFS publisher declaration · Origin length; selected-revision digest concordant"&&
    field(t5[0],"Digest evidence")?.innerText.includes("Selected revision publisher declaration")&&
    t5[0].querySelector(".verification-note")?.innerText==="Not byte-verified. No independently approved expected pin."&&
    field(t5[0],"Rights scope")?.innerText.endsWith("· Pending")&&
    cards.filter(c=>field(c,"Length evidence")?.innerText.startsWith("Not established")).length===7&&
    configs.length===2&&configs.every(c=>field(c,"Length evidence")?.innerText.startsWith("Not established"));
 })()`));
 await layout('Parvulus expanded at 390');
 await viewport(320,720,true);await layout('Parvulus expanded at 320');
 await go('/models/cosmos-policy/#evidence');
 await input('evidence-search','003A:paper');
 await wait('document.querySelectorAll(".evidence-card:not([hidden])").length===1','evidence filter');
 check('evidence search targets exact observation',await value('document.querySelector(".evidence-card:not([hidden])").id==="observation-003A-paper"'));
 await click('#observation-003A-paper a');
 await wait('location.hash==="#observation-003A-paper"','observation link');
 check('stable evidence fragment',await value('document.activeElement.id==="observation-003A-paper"'));
 await viewport(1440,900,false);
 await go('/revision-lab/historical-revision-1/');
 check('historical case is explicitly synthetic',await value('document.querySelector("h1").textContent==="Revision 1"&&document.body.textContent.includes("Synthetic content membership verified")'));
 await click('a[href="/revision-lab/successor-revision-2/"]');
 await wait('location.pathname==="/revision-lab/successor-revision-2/"&&document.readyState==="complete"','successor');
 check('exact successor, not automatic latest',await value('document.querySelector("h1").textContent==="Revision 2"'));
 await go('/revision-lab/empty-manifest/');
 check('empty manifest remains explicit synthetic case',await value('document.querySelector("h1").textContent==="Revision 1"&&[...document.querySelectorAll(".metric")].some(e=>e.querySelector("span")?.textContent==="Sealed assertions"&&e.querySelector("strong")?.textContent==="0")'));
 const missing=await call('Page.navigate',{url:origin+'/models/not-a-candidate/'});
 await wait('location.pathname==="/models/not-a-candidate/"&&document.readyState==="complete"','unknown route');
 check('unknown model route has no fallback',await value('document.body.textContent.trim()==="Not found"'));
 await call('Emulation.setScriptExecutionDisabled',{value:true});
 await call('Page.navigate',{url:origin+'/models/'});
 await wait('location.pathname==="/models/"&&document.readyState==="complete"','no script catalog');
 check('no-script full catalog remains readable',await value('document.querySelectorAll(".model-card:not([hidden])").length===7&&document.getElementById("filters").hidden'));
 await call('Emulation.setScriptExecutionDisabled',{value:false});
 check('no browser exceptions',errors.length===0);
 check('no external page requests',external.length===0);
 assert.deepEqual(await inventory(publicDist),publicBefore,'Public dist changed');
 check('public dist byte-identical after real browser suite',true);
 console.log(JSON.stringify({stage:'READ-01B',engine:version.product,checks:checks.length,viewports:3,routeLayoutChecks:39,externalPageRequests:external.length,exceptions:errors.length,publicDistUnchanged:true,manualVisualReview:false,actualDeviceReview:false}));
}finally{
 if(chrome){try{await call('Browser.close',{},null);}catch{}chrome.kill('SIGTERM');await Promise.race([new Promise(r=>chrome.once('exit',r)),sleep(1500)]);}
 await new Promise(r=>server.close(r));
 await rm(temp,{recursive:true,force:true,maxRetries:3,retryDelay:100});
}
