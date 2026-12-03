// Independent portable commitment implementation. No Python or private inputs.
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const vectors=JSON.parse(readFileSync(new URL('./revision-proof-vectors.json',import.meta.url),'utf8'));
const hash=bytes=>'sha256:'+createHash('sha256').update(bytes).digest('hex');
function frame(fields) {
  const buffers=[];
  for(const field of fields) {
    if(field===null) buffers.push(Buffer.from('-1:','ascii'));
    else {
      assert.equal(typeof field,'string');
      const value=Buffer.from(field,'utf8');
      buffers.push(Buffer.from(value.length+':','ascii'),value);
    }
  }
  return hash(Buffer.concat(buffers));
}
const number=x=>x===null?null:String(x);
assert.equal(frame(vectors.frame.fields),vectors.frame.expected);
assert.notEqual(frame([null]),frame(['']));
assert.notEqual(frame(['é']),frame(['e\u0301']));
for(const {name,expected_ref,expected_export_sha256,bundle:b} of vectors.cases) {
  const r=b.revision;
  const refs=[];
  for(const a of b.assertions) {
    const ref=frame(['wam-artifact-assertion-v1',a.model_id,a.artifact_kind,a.artifact_key,
      a.origin_revision,a.availability,a.locator,a.declared_sha256,a.license_statement,
      a.license_source_uri,a.license_source_revision,a.source_uri,a.source_revision,
      a.source_locator,a.catalog_dataset_id,a.assertion_basis]);
    assert.equal(ref,a.artifact_ref,name);
    assert.equal(a.model_id,r.model_id,name);
    refs.push(ref);
  }
  assert.deepEqual(refs,[...new Set(refs)].sort(),name);
  assert.deepEqual(refs,r.artifact_refs,name);
  const rd=frame(['wam-model-revision-v1',r.model_id,number(r.revision),
    number(r.predecessor_revision),r.predecessor_digest,r.scope,r.classification_revision,
    r.coupling,r.substrate,r.inference_mode,r.architecture_basis,r.architecture_summary,
    r.source_uri,r.source_revision,r.source_locator,r.source_paper_id,r.change_reason,
    number(refs.length),...refs]);
  assert.equal(rd,r.revision_digest,name);
  const s=b.snapshot;
  const sd=frame(['wam-registry-snapshot-v1',number(s.members.length),
    ...s.members.flatMap(m=>[m.model_id,number(m.revision),m.revision_digest])]);
  assert.equal(sd,s.registry_revision,name);
  assert.equal(sd,expected_ref.registry_revision,name);
  assert.equal(expected_ref.model_id,r.model_id,name);
  assert.equal(expected_ref.canonical_url,'https://worldactionmodels.org/models/'+r.model_id.slice(4)+'/',name);
  const selected=s.members.filter(m=>m.model_id===r.model_id);
  assert.equal(selected.length,1,name);
  assert.equal(selected[0].revision,r.revision,name);
  assert.equal(selected[0].revision_digest,rd,name);
  assert.equal(hash(Buffer.from(JSON.stringify(b),'utf8')),expected_export_sha256,name);
  console.log('PASS independent Node golden commitments: '+name);
}
console.log('PASS Node UTF8 frame, null and non-normalization vectors');
