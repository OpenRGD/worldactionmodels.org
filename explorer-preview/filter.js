'use strict';
// UI state only; no storage, network requests or canonical selection.
const form=document.getElementById('filters');
const liveBrowser=typeof window!=='undefined';
const stateKeys=['q','scope','coverage'];
function cleanQuery(x){return String(x??'').replace(/[\u0000-\u001f\u007f]/g,'').trim().slice(0,120);}
function context(search){
 const src=new URLSearchParams(search),out=new URLSearchParams();
 for(const key of stateKeys){
  const value=cleanQuery(src.get(key));
  if(value&&(key==='q'||/^[a-z0-9-]{1,60}$/.test(value)))out.set(key,value);
 }
 return out;
}
function applyContext(params){
 if(!liveBrowser)return;
 const suffix=params.size?'?'+params.toString():'';
 for(const a of document.querySelectorAll('a[data-catalog-context]')){
  const path=a.getAttribute('href').split('?')[0];
  if(/^\/models\/(?:[a-z0-9-]+\/)?$/.test(path))a.setAttribute('href',path+suffix);
 }
}
if(form){
 const q=document.getElementById('search'),s=document.getElementById('scope'),c=document.getElementById('coverage');
 const cards=Array.from(document.querySelectorAll('.model-card'));
 const count=document.getElementById('result-count'),empty=document.getElementById('no-results');
 function readContext(){
  if(!liveBrowser)return;
  const p=context(window.location.search);
  q.value=p.get('q')??'';
  s.value=p.get('scope')??'';if(!s.value)s.value='';
  c.value=p.get('coverage')??'';if(!c.value)c.value='';
 }
 function update(){let n=0;const needle=cleanQuery(q.value).toLowerCase();
  for(const item of cards){
   const match=(!needle||item.textContent.toLowerCase().includes(needle))&&(!s.value||item.dataset.scope===s.value)&&(!c.value||item.dataset.coverage===c.value);
   item.hidden=!match;if(match)n++;
  }
  count.textContent=n+' of '+cards.length+' records';empty.hidden=n!==0;
  if(liveBrowser){
   const p=context(new URLSearchParams({q:q.value,scope:s.value,coverage:c.value}));
   const next=window.location.pathname+(p.size?'?'+p.toString():'')+window.location.hash;
   if(next!==window.location.pathname+window.location.search+window.location.hash)window.history.replaceState(null,'',next);
   applyContext(p);
  }
 }
 readContext();form.hidden=false;
 form.addEventListener('submit',e=>{e.preventDefault();update()});
 form.addEventListener('input',update);form.addEventListener('change',update);
 form.addEventListener('reset',event=>{event.preventDefault();q.value='';s.value='';c.value='';update();});
 if(liveBrowser){
  window.addEventListener('popstate',()=>{readContext();update()});
  window.addEventListener('pageshow',()=>{readContext();update()});
 }
 update();
}
if(liveBrowser){
 applyContext(context(window.location.search));
 const search=document.getElementById('evidence-search');
 const evidence=Array.from(document.querySelectorAll('.evidence-card'));
 const tools=document.querySelector('.evidence-tools');
 function filterEvidence(){
  if(!search)return;
  const needle=cleanQuery(search.value).toLowerCase();
  let n=0;for(const item of evidence){item.hidden=!!needle&&!item.textContent.toLowerCase().includes(needle);if(!item.hidden)n++;}
  document.getElementById('evidence-count').textContent=n+' of '+evidence.length+' observations';
  document.getElementById('evidence-empty').hidden=n!==0;
 }
 if(search&&tools){tools.hidden=false;search.addEventListener('input',filterEvidence);filterEvidence();}
 // Resolve only actual local fragment targets. Reveal ancestor details, preserve
 // native controls and user-opened siblings, and never manufacture a model/profile.
 function revealFragment(){
  let id;try{id=decodeURIComponent(window.location.hash.slice(1));}catch{return;}
  if(!id)return;
  const target=document.getElementById(id);
  if(!target)return;
  if(target.classList.contains('evidence-card')&&target.hidden&&search){search.value='';filterEvidence();}
  for(let n=target;n;n=n.parentElement){if(n.tagName==='DETAILS')n.open=true;}
  const focus=target.tagName==='DETAILS'?target.querySelector(':scope > summary'):target;
  if(focus){
   if(!focus.matches('a,button,input,select,summary,[tabindex]'))focus.setAttribute('tabindex','-1');
   focus.focus({preventScroll:true});
  }
  target.scrollIntoView({block:'start',behavior:'instant'});
 }
 window.addEventListener('hashchange',revealFragment);
 if(window.location.hash)requestAnimationFrame(revealFragment);
 document.addEventListener('click',event=>{
  const a=event.target.closest('a[href^="#"]');
  if(a&&a.hash===window.location.hash)requestAnimationFrame(revealFragment);
 });
}
