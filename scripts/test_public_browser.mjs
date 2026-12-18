// Public informational frontend: installed Chromium, loopback-only static build.
import assert from 'node:assert/strict';
import {spawn,spawnSync} from 'node:child_process';
import {once} from 'node:events';
import {createServer} from 'node:http';
import {readFile,mkdtemp,rm} from 'node:fs/promises';
import {existsSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('../',import.meta.url));
const policy=JSON.parse(await readFile(join(root,'site-policy.json'),'utf8'));
const env={...process.env,VERCEL_ENV:'preview',VERCEL_GIT_COMMIT_REF:'visual-acceptance'};
const build=spawnSync(process.execPath,['build.mjs'],{cwd:root,env,encoding:'utf8',timeout:30000});
assert.equal(build.status,0,build.stderr||'Preview build failed');
const allowed=new Map(policy.owned_routes.map(p=>[p,[p.slice(1)+'index.html','text/html; charset=utf-8']]));
allowed.set('/styles.css',['styles.css','text/css; charset=utf-8']);
allowed.set('/favicon.svg',['favicon.svg','image/svg+xml']);
const server=createServer(async(req,res)=>{
 try{
  const path=new URL(req.url,'http://127.0.0.1').pathname, entry=allowed.get(path);
  if(!entry||req.method!=='GET'){res.writeHead(404);res.end();return}
  res.writeHead(200,{'Content-Type':entry[1],'Cache-Control':'no-store'});
  res.end(await readFile(join(root,'dist',entry[0])));
 }catch{res.writeHead(500);res.end('Local acceptance error')}
});
await new Promise((ok,fail)=>{server.once('error',fail);server.listen(0,'127.0.0.1',ok)});
const origin='http://127.0.0.1:'+server.address().port;
const temp=await mkdtemp(join(tmpdir(),'wam-public-visual-'));
const chromeBin=['/usr/bin/google-chrome','/usr/bin/google-chrome-stable','/usr/bin/chromium','/usr/bin/chromium-browser'].find(existsSync);
let chrome,ws;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const pending=new Map(),external=[],errors=[];
let seq=0,wsFailure;
async function stopChrome(child){
 if(!child?.pid)return;
 for(const signal of ['SIGTERM','SIGKILL']){
  if(child.exitCode!==null||child.signalCode!==null)return;
  const exited=once(child,'exit',{signal:AbortSignal.timeout(2000)});
  child.kill(signal);
  try{await exited;return}
  catch(error){if(error.name!=='AbortError')throw error}
 }
 throw Error('Chromium exit not observed during cleanup');
}
async function waitFor(fn,reason,timeout=15000){
 const until=Date.now()+timeout;
 while(Date.now()<until){if(wsFailure)throw wsFailure;const x=await fn();if(x)return x;await sleep(80)}
 throw Error('Readiness timeout: '+reason);
}
function cdp(method,params={}){
 return new Promise((resolve,reject)=>{
  const id=++seq,timer=setTimeout(()=>{pending.delete(id);reject(Error('CDP timeout: '+method))},12000);
  pending.set(id,{resolve,reject,timer});
  ws.send(JSON.stringify({id,method,params}));
 });
}
async function val(expression){
 const r=await cdp('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
 assert.ok(!r.exceptionDetails,'Browser evaluation error');return r.result.value;
}
async function capture(label,w,h){
 if(process.env.WAM_VISUAL_CAPTURE!=='1')return;
 // Public fixture only; no credentials, user data or external requests.
 const r=await cdp('Page.captureScreenshot',{format:'jpeg',quality:60,clip:{x:0,y:await val('scrollY'),width:w,height:h,scale:w>800?.65:1},captureBeyondViewport:false});
 console.log('WAM_VISUAL '+label+' '+r.data);
}
try{
 assert.ok(chromeBin,'Installed Chromium required, no download fallback');
 chrome=spawn(chromeBin,['--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--disable-background-networking','--no-first-run','--no-default-browser-check','--no-proxy-server','--remote-debugging-address=127.0.0.1','--remote-debugging-port=0','--user-data-dir='+temp,'about:blank'],{stdio:'ignore'});
 chrome.once('error',e=>{wsFailure=e});
 const port=await waitFor(async()=>{try{return (await readFile(join(temp,'DevToolsActivePort'),'utf8')).split('\n')[0]}catch{return null}},'Chromium port');
 const pages=await (await fetch('http://127.0.0.1:'+port+'/json/list',{signal:AbortSignal.timeout(5000)})).json();
 const page=pages.find(t=>t.type==='page');
 assert.ok(page?.webSocketDebuggerUrl,'Page CDP target missing');
 ws=new WebSocket(page.webSocketDebuggerUrl);
 await new Promise((ok,fail)=>{const t=setTimeout(()=>fail(Error('WebSocket startup timeout')),10000);ws.addEventListener('open',()=>{clearTimeout(t);ok()},{once:true});ws.addEventListener('error',()=>{clearTimeout(t);fail(Error('WebSocket failed'))},{once:true})});
 ws.addEventListener('message',e=>{
  const m=JSON.parse(e.data);
  if(m.id&&pending.has(m.id)){const p=pending.get(m.id);pending.delete(m.id);clearTimeout(p.timer);if(m.error)p.reject(Error('CDP '+m.error.message));else p.resolve(m.result)}
  if(m.method==='Runtime.exceptionThrown')errors.push('runtime exception');
  if(m.method==='Network.requestWillBeSent'&&!m.params.request.url.startsWith(origin+'/')&&!m.params.request.url.startsWith('data:')&&!m.params.request.url.startsWith('about:'))external.push(m.params.request.url);
  if(m.method==='Fetch.requestPaused'){
   const q=m.params;
   const local=q.request.url.startsWith(origin+'/');
   if(!local)external.push(q.request.url);
   cdp(local?'Fetch.continueRequest':'Fetch.failRequest',local?{requestId:q.requestId}:{requestId:q.requestId,errorReason:'BlockedByClient'}).catch(e=>{wsFailure=e});
  }
 });
 await cdp('Page.enable');await cdp('Runtime.enable');await cdp('Network.enable');
 await cdp('Fetch.enable',{patterns:[{urlPattern:'*',requestStage:'Request'}]});
 let checked=0;
 for(const [w,h] of [[320,800],[390,844],[768,1024],[1440,900]]){
  await cdp('Emulation.setDeviceMetricsOverride',{width:w,height:h,screenWidth:w,screenHeight:h,deviceScaleFactor:1,mobile:w<600});
  for(const path of policy.owned_routes){
   const url=origin+path;
   const nav=await cdp('Page.navigate',{url});
   assert.ok(!nav.errorText,path+' navigation failed: '+(nav.errorText||''));
   await waitFor(()=>val('location.href === '+JSON.stringify(url)+' && document.readyState === "complete"'),'route '+path);
   await val('document.fonts.ready.then(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true)))))');
   const m=await val('(()=>{const q=s=>[...document.querySelectorAll(s)];const rect=e=>e.getBoundingClientRect();const content=document.querySelector("main");const styles=getComputedStyle(document.body);return {h1:q("h1").length,viewport:document.documentElement.clientWidth,windowWidth:innerWidth,scrollWidth:document.documentElement.scrollWidth,css:document.styleSheets.length,robots:document.querySelector("meta[name=robots]")?.content,nav:q(".nav a").length,overflow:q("main h1,main h2,main h3,main p,main .card,main .button, .masthead a, .ecosystem-bar a, main li").filter(e=>{const r=rect(e);return r.width>0&&(r.left < -1 || r.right > document.documentElement.clientWidth+1)}).map(e=>e.textContent.slice(0,55)),height:rect(content).height,color:styles.color,bodyFont:styles.fontSize,fragmentErrors:q("a[href^=\\"#\\"]").filter(e=>!document.getElementById(e.getAttribute("href").slice(1))).length}})()');
   assert.equal(m.h1,1,path+' H1');assert.equal(m.windowWidth,w,path+' outer viewport');assert.ok(m.viewport>0&&m.viewport<=w&&w-m.viewport<=20,path+' scrollbar geometry');
   assert.ok(m.scrollWidth<=m.viewport+1,path+' horizontal overflow '+JSON.stringify(m));
   assert.deepEqual(m.overflow,[],path+' element clipping');assert.ok(m.css>=1&&m.height>0&&m.bodyFont==='16px',path+' styles');
   assert.equal(m.robots,'noindex,follow',path+' preview robots');assert.equal(m.nav,6,path+' navigation');
   assert.equal(m.fragmentErrors,0,path+' fragments');checked++;
   if(w===390||w===1440){
    await val('scrollTo(0,0);new Promise(r=>requestAnimationFrame(()=>r(true)))');
    await capture(w+'_'+(path==='/'?'home':path.split('/')[1]),w,h);
    if((path==='/methodology/'||path==='/what-is-a-world-action-model/')&&w===1440){
     await val('document.querySelector(".article-layout").scrollIntoView();new Promise(r=>requestAnimationFrame(()=>r(true)))');
     await capture(w+'_'+path.split('/')[1]+'_body',w,h);
    }
   }
   console.log('PASS visual geometry '+w+' '+path+' width='+m.scrollWidth);
  }
 }
 assert.equal(checked,28);
 // Real keyboard navigation to the first skip link.
 await cdp('Page.navigate',{url:origin+'/'});
 await waitFor(()=>val('location.pathname === "/" && document.readyState === "complete"'),'keyboard home');
 await cdp('Input.dispatchKeyEvent',{type:'keyDown',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
 await cdp('Input.dispatchKeyEvent',{type:'keyUp',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
 assert.equal(await val('document.activeElement?.getAttribute("href")'),'#content','Skip link not keyboard reachable');
 await cdp('Input.dispatchKeyEvent',{type:'keyDown',key:'Enter',code:'Enter',windowsVirtualKeyCode:13,text:'\r'});
 await cdp('Input.dispatchKeyEvent',{type:'keyUp',key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
 await waitFor(()=>val('location.hash === "#content"'),'skip destination');
 assert.deepEqual(errors,[],'Runtime exceptions');assert.deepEqual(external,[],'External page requests');
}finally{
 for(const p of pending.values()){clearTimeout(p.timer);p.reject(Error('Closing visual acceptance'))}pending.clear();
 if(ws)ws.close();
 try{await stopChrome(chrome)}
 finally{server.closeAllConnections();await new Promise(r=>server.close(r))}
 // Chromium helpers may finish writing the profile just after the parent exits.
 await rm(temp,{recursive:true,force:true,maxRetries:5,retryDelay:100});
}
console.log('PASS PUBLIC_VISUAL: 28 route/viewport layouts, preview noindex, local styles, fragment links, keyboard skip, zero external requests/runtime exceptions');
