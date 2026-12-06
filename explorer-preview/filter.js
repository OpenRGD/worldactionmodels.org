'use strict';
const form=document.getElementById('filters');
if(form){
 const q=document.getElementById('search'),s=document.getElementById('scope'),c=document.getElementById('coverage');
 const cards=Array.from(document.querySelectorAll('.model-card'));
 const count=document.getElementById('result-count'),empty=document.getElementById('no-results');
 function update(){let n=0;const needle=q.value.trim().toLowerCase();
  for(const item of cards){
   const match=(!needle||item.textContent.toLowerCase().includes(needle))&&(!s.value||item.dataset.scope===s.value)&&(!c.value||item.dataset.coverage===c.value);
   item.hidden=!match;if(match)n++;
  }
  count.textContent=n+' of '+cards.length+' records';empty.hidden=n!==0;
 }
 form.addEventListener('submit',e=>{e.preventDefault();update()});
 form.addEventListener('input',update);form.addEventListener('change',update);
 form.addEventListener('reset',()=>queueMicrotask(update));
 update();
}
