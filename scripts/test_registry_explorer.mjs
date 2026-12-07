// Build/render conformance, not a browser or release acceptance.
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {readFileSync,readdirSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {runInNewContext} from 'node:vm';
const root=new URL('../',import.meta.url),dist=new URL('dist/',root),preview=new URL('.registry-explorer-preview/dist/',root);
function inventory(dir,prefix=''){
 return readdirSync(dir,{withFileTypes:true}).flatMap(e=>{
   const name=prefix+e.name,path=new URL(e.name+(e.isDirectory()?'/':''),dir);
   return e.isDirectory()?inventory(path,name+'/'):[[name,createHash('sha256').update(readFileSync(path)).digest('hex')]];
 }).sort((a,b)=>a[0].localeCompare(b[0]));
}
const publicBefore=inventory(dist);
function build(){
 const p=spawnSync(process.execPath,['scripts/preview_registry_explorer.mjs'],{cwd:fileURLToPath(root),encoding:'utf8',timeout:90000});
 assert.equal(p.status,0,p.stderr||'Preview refused');
}
build();
const first=inventory(preview);
const slugs=['unipi','vpp','dreamzero','cosmos-policy','mimic-video','dreamdojo','parvulus'];
const cases=['historical-revision-1','successor-revision-2','empty-manifest'];
const expected=['index.html','models/index.html','revision-lab/index.html','styles.css','robots.txt','explorer.js',
 ...slugs.map(x=>'models/'+x+'/index.html'),...cases.map(x=>'revision-lab/'+x+'/index.html')].sort();
assert.deepEqual(first.map(x=>x[0]).sort(),expected);
for(const [path] of first.filter(x=>x[0].endsWith('.html'))){
 const html=readFileSync(new URL(path,preview),'utf8');
 assert.ok(html.includes('noindex,nofollow'));
 assert.ok(html.includes('Content-Security-Policy'));
 assert.ok(!html.includes('rel="canonical"'));
 assert.ok(!html.includes('publisher-request-')&&!html.includes('source_paper_id')&&!html.includes('catalog_dataset_id'));
 for(const match of html.matchAll(/href="(\/[^"]*)"/g)){
  const target=match[1].slice(1);
  assert.ok(expected.includes(target.endsWith('/')||target===''?target+'index.html':target),path+': '+target);
 }
}
const catalog=readFileSync(new URL('models/index.html',preview),'utf8');
assert.equal((catalog.match(/class="card model-card"/g)||[]).length,7);
assert.ok(catalog.includes('aria-live="polite"')&&catalog.includes('id="search"')&&catalog.includes('id="scope"'));
assert.ok(!catalog.includes('wam:fixture-'));
const cosmos=readFileSync(new URL('models/cosmos-policy/index.html',preview),'utf8');
assert.ok(cosmos.includes('Historical declaration (not selected pin)')&&cosmos.includes('t5-cache-miss-path')&&cosmos.includes('base-visual-tokenizer'));
const par=readFileSync(new URL('models/parvulus/index.html',preview),'utf8');
assert.ok(par.includes('projected-embedding-cache')&&par.includes('No admitted model revision'));
assert.ok(catalog.includes('data-catalog-context')&&catalog.includes('Pending rights scopes'));
assert.ok(cosmos.includes('phase-libero-predict2-inference')&&cosmos.includes('files-libero-predict2')&&cosmos.includes('rights-libero-predict2-cosmos-policy'));
assert.ok(par.includes('id="evidence-search"')&&par.includes('data-catalog-context'));
const historical=readFileSync(new URL('revision-lab/historical-revision-1/index.html',preview),'utf8');
assert.ok(historical.includes('Synthetic content membership verified')&&!historical.includes('example.invalid'));
assert.equal(readFileSync(new URL('robots.txt',preview),'utf8'),'User-agent: *\nDisallow: /\n');
assert.deepEqual(inventory(dist),publicBefore,'Public dist changed');
build();
assert.deepEqual(inventory(preview),first,'Nondeterministic local build');
assert.deepEqual(inventory(dist),publicBefore,'Public dist changed on rebuild');
// Exercise actual filter script with a small deterministic DOM stand-in, not browser QA.
const handlers={},elements={
 filters:{addEventListener:(name,fn)=>{handlers[name]=fn}},
 search:{value:''},scope:{value:''},coverage:{value:''},
 'result-count':{textContent:''},'no-results':{hidden:true}
};
const cards=[
 {textContent:'Cosmos Policy joint',dataset:{scope:'core',coverage:'detailed'}},
 {textContent:'Parvulus boundary',dataset:{scope:'boundary-candidate',coverage:'detailed'}},
 {textContent:'UniPi cascaded',dataset:{scope:'core',coverage:'lineage'}}
];
runInNewContext(readFileSync(new URL('explorer.js',preview),'utf8'),{
 document:{getElementById:id=>elements[id],querySelectorAll:()=>cards},queueMicrotask:fn=>fn()
});
assert.equal(elements['result-count'].textContent,'3 of 3 records');
elements.scope.value='core';elements.coverage.value='detailed';handlers.change();
assert.deepEqual(cards.map(x=>x.hidden),[false,true,true]);
elements.search.value='missing';handlers.input();
assert.equal(elements['no-results'].hidden,false);
let resetPrevented=false;handlers.reset({preventDefault:()=>{resetPrevented=true}});assert.ok(resetPrevented);
assert.deepEqual(cards.map(x=>x.hidden),[false,false,false]);
let prevented=false;handlers.submit({preventDefault:()=>{prevented=true}});assert.ok(prevented);
console.log('PASS local Explorer: 13 HTML pages, exact output list, 7 catalog identities, local links, filter behavior, preview isolation and deterministic rebuild; browser acceptance is a separate step');
