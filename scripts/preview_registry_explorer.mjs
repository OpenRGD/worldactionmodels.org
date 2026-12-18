// Local-only read-model preview. Reuse site.mjs; never modify public dist.
import {spawnSync} from 'node:child_process';
import {readFileSync,writeFileSync,mkdirSync,readdirSync,lstatSync,existsSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';

const root=new URL('../',import.meta.url);
// The public site.mjs now owns seven public routes, discovery and feeds.
// Reuse the exact historical shell only for this offline Explorer; do not
// copy the current public policy or broaden its route/asset allowlist.
const legacyBlob='e8e0180e2d957687b122510ed34054ea05a38712';
const legacy=spawnSync('git',['cat-file','blob',legacyBlob],{
 cwd:fileURLToPath(root),timeout:15000,maxBuffer:128*1024,
 env:{...process.env,GIT_NO_LAZY_FETCH:'1',GIT_NO_REPLACE_OBJECTS:'1',GIT_ALLOW_PROTOCOL:'',GIT_TERMINAL_PROMPT:'0'}
});
if(legacy.error||legacy.status!==0)throw Error('Historical Explorer renderer unavailable locally');
const legacyHash=createHash('sha1').update('blob '+legacy.stdout.length+'\0','ascii').update(legacy.stdout).digest('hex');
if(legacyHash!==legacyBlob)throw Error('Historical Explorer renderer drift');
const {site,esc}=await import('data:text/javascript;base64,'+legacy.stdout.toString('base64'));
const preview=new URL('.registry-explorer-preview/',root);
const out=new URL('dist/',preview);
function runProjection(){
  const candidates=process.platform==='win32'?[['py','-3'],['python']]:[['python3'],['python']];
  for(const [cmd,...args] of candidates){
    const p=spawnSync(cmd,[...args,'-c','import sys; sys.exit(0 if sys.version_info >= (3,9) else 1)'],{stdio:'ignore'});
    if(p.error||p.status!==0)continue;
    const r=spawnSync(cmd,[...args,'-X','utf8','scripts/registry_read_model.py'],{
      cwd:fileURLToPath(root),encoding:'utf8',maxBuffer:2*1024*1024,timeout:60000});
    if(r.error||r.status!==0)throw Error('Local reviewed projection refused');
    return JSON.parse(r.stdout);
  }
  throw Error('Python 3.9+ required');
}
// Validate all inputs before touching preview output. No automatic fallback to latest.
const view=runProjection();
if(Object.values(view.authority).some(Boolean))throw Error('Authority boundary');
if(existsSync(preview)&&lstatSync(preview).isSymbolicLink())throw Error('Unsafe preview directory');
mkdirSync(preview,{recursive:true});
if(existsSync(out)&&lstatSync(out).isSymbolicLink())throw Error('Unsafe output directory');
const {page,put,finish}=site({key:'knowledge',dir:new URL('local.mjs',preview),
  nav:[['/models/','Catalog'],['/revision-lab/','Revision lab']]});
const E=esc;
const human=s=>E(String(s??'Not established').replaceAll('_',' '));
const status=s=>'<span class="pill">'+E(s)+'</span>';
const notice='<p class="notice"><strong>Local design preview.</strong> Editorial candidates only. No acquisition, execution, rights or publication authority. Not a complete or independently verified registry.</p>';
const empty=s=>'<p class="empty">'+E(s)+'</p>';
const modelHref=m=>'/models/'+E(m.slug)+'/';
const profileHref=p=>'#profile-'+E(p.id);
const backCatalog='<a href="/models/" class="small back-catalog" data-catalog-context>← Back to catalog</a>';
const provenance='<p class="small muted provenance">Documentary review '+E(view.review_date)+' · Local snapshot, not live status. <span>SYNC-05 '+codePin(view.central_checkpoint)+'</span></p>';
function codePin(x){return '<code title="'+E(x)+'">'+E(x.slice(0,8))+'</code>';}
function disclosure(title,body,open=false,id=''){
 return '<details class="subpanel"'+(id?' id="'+E(id)+'"':'')+(open?' open':'')+'><summary>'+title+'</summary><div class="subpanel-body">'+body+'</div></details>';
}
function facts(pairs){return '<dl class="facts">'+pairs.map(([label,value])=>'<dt>'+E(label)+'</dt><dd>'+value+'</dd>').join('')+'</dl>';}
function evidenceId(e){return 'observation-'+E(e.stage)+'-'+E(e.id);}

const phaseNames={inference:'Inference requirements',evaluation:'Evaluation requirements',training_lineage:'Training lineage — deferred',conditional:'Conditional — not selected'};
const number=x=>Number(x).toLocaleString('en-US');
const table=(heads,rows)=>'<div class="table-wrap" tabindex="0" role="region" aria-label="'+E(heads.join(', '))+'"><table><thead><tr>'+heads.map(h=>'<th scope="col">'+E(h)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map((v,i)=>i===0?'<th scope="row">'+v+'</th>':'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
const code=x=>'<code>'+E(x??'Not established')+'</code>';
const list=xs=>'<ul>'+xs.map(x=>'<li>'+E(x)+'</li>').join('')+'</ul>';
function metrics(pairs){
 return '<div class="metrics">'+pairs.map(([label,value])=>'<div class="metric"><span>'+E(label)+'</span><strong>'+E(value)+'</strong></div>').join('')+'</div>';
}
const count=view.counts;
page('/','Model Explorer','Local read-only registry design preview',
 '<p class="eyebrow">Registry workspace / offline</p><h1>Explore the evidence behind the models.</h1>'+
 '<p class="lead">Browse existing editorial identities and documented dependency profiles. Distinguish a source declaration from an admitted revision, verified bytes and independent evidence.</p>'+notice+provenance+
 metrics([['Candidate families',count.models],['Documentary profiles',count.profiles],['Admitted revisions',count.admitted_revisions]])+
 '<div class="grid"><article class="card"><h2><a href="/models/">Browse the catalog</a></h2><p>Filter taxonomy and inspect model profiles, source observations and missing requirements.</p></article>'+
 '<article class="card"><h2><a href="/revision-lab/">Explore historical revisions</a></h2><p>Three existing synthetic golden cases demonstrate exact snapshot and membership resolution, without attaching fictitious revisions to real models.</p></article></div>');
const cards=view.models.map(m=>{
 const detailed=m.profiles.some(p=>p.coverage==='file_requirements');
 return '<article class="card model-card" data-scope="'+E(m.scope)+'" data-coverage="'+(detailed?'detailed':'lineage')+'">'+
 '<div class="card-top"><span class="tag">'+human(m.scope)+'</span>'+status(m.decision)+'</div><h2><a href="'+modelHref(m)+'" data-catalog-context>'+E(m.name)+'</a></h2>'+
 '<p class="muted small">'+code(m.id)+' · '+E(m.year??'Date unreviewed')+'</p><p>'+E(m.summary)+'</p>'+
 '<dl class="mini"><dt>Coupling</dt><dd>'+human(m.coupling)+'</dd><dt>Substrate</dt><dd>'+human(m.substrate)+'</dd><dt>Profiles</dt><dd>'+m.profiles.length+' · '+(detailed?'Detailed file requirements':'Lineage only')+'</dd></dl>'+
 '<a class="detail-link" href="'+modelHref(m)+'" data-catalog-context>View '+E(m.name)+' record</a></article>';
}).join('');
page('/models/','Model catalog','Read-only catalog of the existing editorial seed',
 '<p class="eyebrow">Registry / catalog</p><h1>Model catalog</h1><p class="lead">Seven existing model records, separated by scope, not ranked by performance.</p>'+notice+
 provenance+metrics([['Candidate families',count.models],['Documentary profiles',count.profiles],['Detailed profiles',count.detailed_profiles],['Pending rights scopes',count.rights_scopes]])+
 '<noscript><p class="notice">Search and filters require JavaScript. All records remain available below.</p></noscript><form id="filters" class="filters" role="search" aria-label="Filter catalog" hidden><label>Search models<input id="search" type="search" maxlength="120" placeholder="Name, identifier, architecture" autocomplete="off"></label>'+
 '<label>Taxonomy<select id="scope"><option value="">All scopes</option>'+[...new Set(view.models.map(m=>m.scope))].map(s=>'<option value="'+E(s)+'">'+human(s)+'</option>').join('')+'</select></label>'+
 '<label>Documentation<select id="coverage"><option value="">All coverage</option><option value="detailed">Detailed file requirements</option><option value="lineage">Lineage only</option></select></label>'+
 '<button type="reset">Clear filters</button></form><p id="result-count" aria-live="polite" aria-atomic="true" class="muted">'+count.models+' records</p>'+
 '<div class="grid catalog" id="catalog">'+cards+'</div><p id="no-results" class="empty" hidden>No models match these filters. Clear filters to return to all records.</p>');

function fileCard(f,p){
 const lf=f.lf_declaration;
 let length=f.exact_length_metadata==null?'Not established':number(f.exact_length_metadata)+' B · '+human(f.size_basis);
 if(lf){
  // Attribution belongs to the visible length, not only the collapsed digest.
  const basis=lf.basis==='publisher_parent_pointer_and_selected_diff_concordance'
    ?'Historical LFS publisher declaration · Parent-pointer concordance; selected-revision length not established'
    :lf.basis==='selected_pointer_digest_and_last_change'
      ?'LFS publisher declaration · Origin length; selected-revision digest concordant'
      :'LFS publisher origin declaration · '+human(lf.basis);
  length=number(lf.length)+' B · '+basis;
 }
 else if(f.exact_length_metadata==null&&f.publisher_size_label)length+=' · Publisher rounded size: '+E(f.publisher_size_label);
 let digest=f.publisher_sha256_candidate?code(f.publisher_sha256_candidate)+'<br><span class="small">Selected revision publisher declaration</span>':'No selected-revision digest';
 if(lf&&!f.publisher_sha256_candidate)digest+=disclosure('Historical declaration (not selected pin)',code(lf.sha256)+'<p class="small">'+human(lf.basis)+'</p>');
 const rightsLink='<a href="#rights-'+E(p.id)+'-'+E(f.rights_scope)+'">'+E(f.rights_scope)+'</a> · Pending';
 return '<article class="file-card"><h4>'+code(f.path)+'</h4><p class="small muted">'+E(f.repository)+'</p>'+
 '<p class="small">'+E(f.component)+' · '+E(phaseNames[f.phase])+'</p>'+
 facts([['Requested revision',code(f.revision)],['Source observation',E(f.source)+' · '+human(f.source_confidence)],
 ['Length evidence',length],['Digest evidence',digest],...(lf?[['Origin revision',code(lf.origin_revision)]]:[]),
 ['Rights scope',rightsLink],['Loader gate',human(f.loader_gate)]])+
 '<p class="verification-note"><strong>Not byte-verified.</strong> No independently approved expected pin.</p></article>';
}
function componentCard(r){
 return '<article class="component-card"><div class="component-title"><h4>'+code(r.id)+'</h4><span class="small muted">'+human(r.role)+'</span></div>'+
 '<p class="small">Slot: '+E(r.slot??'No reviewed slot binding')+' · '+(r.file_refs===null?'File requirements not enumerated':E(r.file_refs)+' documentary file references')+'</p>'+
 (r.gaps.length?disclosure('Unresolved requirements ('+r.gaps.length+')',list(r.gaps)):empty('No additional gap listed here; not a clearance.'))+'</article>';
}
function profileBody(p){
 const phases=Object.entries(p.phases).map(([phase,rows])=>
   disclosure(E(phaseNames[phase])+' <span class="muted">('+rows.length+')</span>',
     rows.length?'<div class="component-grid">'+rows.map(componentCard).join('')+'</div>':
     empty('No requirement recorded for this phase. This is not a completeness or permission claim.'),
     phase==='inference','phase-'+p.id+'-'+phase)).join('');
 const edges=p.edges.length?disclosure('Documentary relationships ('+p.edges.length+')',table(['From','Relation','To','Phase'],p.edges.map(e=>[code(e.from),human(e.relation),code(e.to),human(e.phase)]))):'';
 const files=p.coverage==='file_requirements'?
   '<h3>File &amp; rights evidence</h3><div class="jump-links"><a href="#files-'+E(p.id)+'">File references ('+p.files.length+')</a><a href="#rights-'+E(p.id)+'">Rights decisions ('+p.rights.length+')</a></div>'+
   disclosure('Exact file requirements ('+p.files.length+')','<p class="muted">Documentary references, not an accepted manifest. Metadata length and publisher SHA-256 are separate from approved expected pins and observed bytes.</p>'+
      '<div class="file-grid">'+p.files.map(f=>fileCard(f,p)).join('')+'</div>',false,'files-'+p.id)+
   disclosure('Scoped rights decisions ('+p.rights.length+')','<div class="file-grid">'+p.rights.map(r=>
      '<article class="file-card" id="rights-'+E(p.id)+'-'+E(r.id)+'" tabindex="-1"><h4>'+code(r.id)+'</h4>'+
      facts([['Declaration',E(r.label??'Unknown')],['Evidence basis',human(r.basis)],['Revision',code(r.revision)],['Decision',E(r.decision)]])+'</article>').join('')+'</div>',false,'rights-'+p.id)+
   (p.alternatives.length?disclosure('Optional alternatives — not selected',table(['Alternative','Phase','Selection'],p.alternatives.map(a=>[code(a.id),human(a.phase),E(a.selection)]))):''):
   empty('Detailed file inventory and scoped rights review not enumerated for this profile. No inference of readiness.');
 return '<p>'+E(p.note)+'</p><p class="small muted">'+(p.coverage==='file_requirements'?'003C / 004A file requirements with 005A/B declaration overlays.':'003B phase-aware documentary closure.')+'</p>'+
  '<div class="phase-summary">'+Object.entries(p.phases).map(([phase,rows])=>'<a href="#phase-'+E(p.id)+'-'+E(phase)+'"><strong>'+rows.length+'</strong><span>'+E(phaseNames[phase])+'</span></a>').join('')+'</div>'+
  '<h3>Dependency phases</h3>'+phases+edges+files;
}
function profileIndex(m){
 return '<div class="profile-index">'+m.profiles.map(p=>'<a href="'+profileHref(p)+'" class="profile-jump"><strong>'+E(p.id)+'</strong><span class="small">'+human(p.kind)+' · '+(p.coverage==='file_requirements'?'Detailed file requirements':'Lineage only')+'</span><span class="small">HOLD · '+p.phases.inference.length+' inference requirements</span></a>').join('')+'</div>';
}
function evidenceBody(m){
 return '<div class="evidence-tools" hidden><label>Find an observation<input id="evidence-search" type="search" maxlength="120" placeholder="ID, type, revision or text"></label><p id="evidence-count" aria-live="polite" aria-atomic="true"></p></div>'+
 '<div class="evidence-grid">'+m.evidence.map(e=>'<article class="evidence-card" id="'+evidenceId(e)+'" tabindex="-1"><h3>'+code(e.stage+':'+e.id)+'</h3><p class="small">'+human(e.kind)+' · '+human(e.observation)+'</p><p class="small">Revision: '+code(e.revision)+'</p><p>'+E(e.note)+'</p><a class="small" href="#'+evidenceId(e)+'">Link to this observation</a></article>').join('')+'</div>'+
 '<p id="evidence-empty" class="empty" hidden>No source observations match this search.</p>';
}
for(const m of view.models){
 const detail=m.profiles.map((p,i)=>'<details class="profile" id="profile-'+E(p.id)+'"'+(i===0?' open':'')+'><summary><span><strong>'+E(p.id)+'</strong> <span class="muted small">'+human(p.kind)+'</span></span>'+status('HOLD')+'</summary><div class="profile-body">'+profileBody(p)+'</div></details>').join('');
 const links=m.sources.map(u=>'<li><a href="'+E(u)+'" rel="noreferrer noopener">'+E(u)+'</a></li>').join('');
 page(modelHref(m),m.name,'Local documentary model record',
  backCatalog+'<p class="eyebrow">Candidate / '+human(m.scope)+'</p><div class="title-row"><h1>'+E(m.name)+'</h1>'+status(m.decision)+'</div><p class="lead">'+E(m.summary)+'</p>'+notice+provenance+
  '<nav class="tabs" aria-label="Model sections"><a href="#overview">Overview</a><a href="#dependencies">Dependencies</a><a href="#artifacts">Artifacts</a><a href="#evidence">Evidence</a><a href="#revisions">Revisions</a></nav>'+
  metrics([['Documentary profiles',m.profiles.length],['Reviewed artifact slots',m.slots.length],['Admitted revision','None shown']])+
  '<section id="overview"><h2>Overview</h2><div class="card"><dl><dt>Editorial identifier</dt><dd>'+code(m.id)+'</dd><dt>Coupling</dt><dd>'+human(m.coupling)+'</dd><dt>Substrate</dt><dd>'+human(m.substrate)+'</dd><dt>Inference</dt><dd>'+human(m.inference)+'</dd><dt>Paper observation</dt><dd>'+E(m.paper.arxiv)+' · '+(m.paper.observed_version===null?'Version not established':'v'+E(m.paper.observed_version))+' · '+human(m.paper.observation)+'</dd><dt>Independent execution</dt><dd>Not established</dd></dl><h3>Primary source links</h3><ul>'+links+'</ul></div></section>'+
  '<section id="dependencies"><h2>Profiles &amp; dependency phases</h2><p>Open a documented assembly. Inference, evaluation, training lineage and conditional dependencies remain distinct. Expanding a profile does not select or authorize it.</p>'+profileIndex(m)+detail+'</section>'+
  '<section id="artifacts"><h2>Reviewed artifact slots</h2><p>Documentary slot labels, not admitted artifact assertions or a complete selected manifest.</p>'+
  table(['Kind / key','Review status','License declaration','Declaration basis'],m.slots.map(a=>[code(a.kind+':'+a.key),human(a.observation)+'<br><span class="small">'+(a.baseline_slot?'Inherited slot':'Proposed additional slot')+'</span>',E(a.license_label??'Unknown'),human(a.license_basis??'Not reviewed')]))+'</section>'+
  '<section id="evidence"><h2>Source evidence</h2><p>Observations from the existing 003A/003B review records. Source metadata and Git text do not establish external binary integrity, source authenticity, legal permission or reproducibility.</p>'+
  evidenceBody(m)+
  '<p class="small muted">Private source records, raw assertions, physical locators, publisher drafts and receipts are not projected.</p></section>'+
  '<section id="revisions"><h2>Registry revisions</h2>'+empty('No admitted model revision or resolved canonical ModelRef is present in this offline view. Publisher commits above are source revisions, not registry revisions. No “latest” fallback.')+
  '<p><a href="/revision-lab/">Inspect the separate synthetic revision lab</a> to review the intended historical navigation.</p></section>');
}
page('/revision-lab/','Revision laboratory','Existing synthetic golden cases only',
 '<p class="eyebrow">Synthetic fixtures / not catalog entries</p><h1>Revision laboratory</h1><p class="lead">Select an exact historical snapshot case. Each record is resolved with the existing owner proof and synthetic disclosure checks, not a fabricated revision of a real model.</p>'+
 '<p class="notice"><strong>Synthetic only.</strong> These fixtures are excluded from the seven-model catalog. Membership is not authenticity, source verification or current eligibility.</p>'+
 '<div class="grid">'+view.fixtures.map(f=>'<article class="card"><p class="tag">Synthetic · '+E(f.model_id)+'</p><h2><a href="/revision-lab/'+E(f.case)+'/">'+human(f.case)+'</a></h2><p>Revision '+E(f.model_revision)+' · '+E(f.assertion_count)+' assertions</p><p class="small">'+code(f.registry_revision)+'</p></article>').join('')+'</div>');
for(const f of view.fixtures)page('/revision-lab/'+E(f.case)+'/','Synthetic revision '+f.model_revision,'Exact existing golden vector summary',
 '<a href="/revision-lab/" class="small">← Revision laboratory</a><p class="eyebrow">Synthetic case · '+E(f.case)+'</p><h1>Revision '+E(f.model_revision)+'</h1><p class="notice">Synthetic content membership verified against exact reviewed fixture pins. No current eligibility, authenticated owner, real rights, artifact byte or publication authority.</p>'+
 metrics([['Revision',f.model_revision],['Sealed assertions',f.assertion_count],['Current eligibility','Unverified']])+
 '<div class="card"><dl><dt>Fixture model ID</dt><dd>'+code(f.model_id)+'</dd><dt>Snapshot commitment</dt><dd>'+code(f.registry_revision)+'</dd><dt>Revision commitment</dt><dd>'+code(f.revision_digest)+'</dd><dt>Export bytes commitment</dt><dd>'+code(f.export_sha256)+'</dd><dt>Membership</dt><dd>Verified (synthetic)</dd><dt>Predecessor history</dt><dd>Not verified</dd></dl></div>'+
 '<h2>Other exact cases</h2><div class="grid">'+view.fixtures.filter(x=>x.case!==f.case).map(x=>'<article class="card"><a href="/revision-lab/'+E(x.case)+'/">'+human(x.case)+'</a><p>Revision '+x.model_revision+' · '+x.assertion_count+' assertions</p></article>').join('')+'</div>');
finish();

// Preview-only styles and filter script; no external resources or network APIs.
put('styles.css',readFileSync(new URL('styles.css',out),'utf8')+'\n'+readFileSync(new URL('explorer-preview/styles.css',root),'utf8'));
put('explorer.js',readFileSync(new URL('explorer-preview/filter.js',root),'utf8'));
put('robots.txt','User-agent: *\nDisallow: /\n');
// Remove canonical tags generated by the normal public shell. Local-only routes
// must not claim public canonical URLs.
const csp="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self'; connect-src 'none'; base-uri 'none'; form-action 'none'";
function rewrite(dir){
 for(const e of readdirSync(dir,{withFileTypes:true})){
  const path=new URL(e.name+(e.isDirectory()?'/':''),dir);
  if(e.isDirectory())rewrite(path);
  else if(e.isFile()&&e.name==='index.html'){
   let html=readFileSync(path,'utf8').replace(/<link rel="canonical" href="[^"]*">/g,'')
      .replace('content="noindex,follow"','content="noindex,nofollow"')
      .replace('<head>','<head><meta http-equiv="Content-Security-Policy" content="'+csp+'"><meta name="referrer" content="no-referrer">')
      .replace('Foundation preview · 2 December 2026','Local Registry Explorer preview · SYNC-05')
      .replace('<main id="content">','<main id="content" tabindex="-1">')
      .replace('</body>','<script src="/explorer.js" defer></script></body>');
   // Local navigation targets may receive focus without adding tab stops.
   html=html.replace(/<section id="([^"]+)">/g,'<section id="$1" tabindex="-1">');
   writeFileSync(path,html);
  }
 }
}
rewrite(out);
console.log('Local-only Registry Explorer: '+fileURLToPath(out));
