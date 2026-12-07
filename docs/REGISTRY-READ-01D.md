# WAM-KNOW-READ-01D — Governed Read Candidate & Negative Conformance Review

User-authorized owner-local review after [DB-004C handoff](https://github.com/OpenRGD/worldactionmodels.org/pull/9#issuecomment-7479673226) and [gate closure](https://github.com/OpenRGD/worldactionmodels.org/pull/9#issuecomment-7479683842). SYNC-06 starts at 0/3. Distinct new evidence: two reproduced cursor findings and concrete source/projection acceptance limits. Request one increment (1/3, pending regia recognition); STOP at shared boundary. No new read engine, crosswalk, adapter, IAM, catalog, DTO, wire, API, migration, grant, source ingestion, canonical identity, real disclosure, provider operation or publication. Review of synthetic candidate only.

## 1. Exact candidate and evidence

Knowledge parent #9 5cf3bb463f4f656583971458c2a5167501e4f8ad; [READ-01C](REGISTRY-READ-01C.md) blob f323f4762dcc7224dc35a8b6f5c8a63c14ad8976. Central #21 candidate fce75a11349d28f49d1beae44edfc570a8a96ff1 (parent d66e1ddb52f61b9891f3814bda0c74cca2bc821d). Reviewed sources:

| Source (exact central commit) | Git blob |
|---|---|
| [governed_read.py](https://github.com/italiarobotica/italiarobotica/blob/fce75a11349d28f49d1beae44edfc570a8a96ff1/database/tests/wam_db_004c/governed_read.py) | 5c54dd0829ad389949e2a1cc0ad1d3968d004795 |
| [test_governed_read.py](https://github.com/italiarobotica/italiarobotica/blob/fce75a11349d28f49d1beae44edfc570a8a96ff1/database/tests/wam_db_004c/test_governed_read.py) | 83a3e433b6f1e146abdccd22f02585f5c8c6c93c |
| [Coverage manifest](https://github.com/italiarobotica/italiarobotica/blob/fce75a11349d28f49d1beae44edfc570a8a96ff1/docs/operations/WAM-DB-004C-conformance.json) | 635982a5498f1460ca2d0314352eb409d9a79c18 |
| Technical report | a3ec91b86c10f9c555d5188629c4d3b42de7c5b8 |
| DB03B.3 acceptance.sql | 1ae603d22e8b809f6c42d39e1c9072692d652fcc |
| verify_commissioning.py | 98638f84ed3ba3bbb2ed665a6c26193b5d897a2f |
| exercise_candidate.py | ce8a3db5e15f9a358e497c1c48195f946d161201 |

Direct exact-head run metadata: [shared 47803810478](https://github.com/italiarobotica/italiarobotica/actions/runs/47803810478), [research 47803810520](https://github.com/italiarobotica/italiarobotica/actions/runs/47803810520), [web 47803810487](https://github.com/italiarobotica/italiarobotica/actions/runs/47803810487) SUCCESS, all six shared jobs SUCCESS including [private-metadata 146576399931](https://github.com/italiarobotica/italiarobotica/actions/runs/47803810478/job/146576399931). Central acceptance reports 15/15 methods, 1.792s on disposable PostgreSQL; inspected all methods and reused fixture prefix, not independent log decoding or a local PostgreSQL rerun. Knowledge parent PR CI 47678584138 SUCCESS.

Complete recursive Git tree comparison at review: 17/17 inherited groups, 40/40 copies exact, 11/11 central local manifest pins exact, seed blob eed4fb698fe8c9783580b9427bc683f169d4dfd8 unchanged. 20/21 original SYNC-05 observed entries exact; sole supersession central additive workflow 748e91886c2bd44b8b3f9b6f19f055685cd28a84 -> 27088195a012737d82a053f32c860599f8bc5905; from SYNC-06 baseline 609ea82a... +133/-0 workflow lines. At that inspection Research #8 d45056623ca3c27fb12e8d1c149a942fc18ce6aa, Execution #4 fed3b360ffe371c34d173325fbf24747803ba261, CMS #26 893c12793dea64ce0b4818a21d1eb97ee03a9d0d. Before write central advanced to 80d33108659b7aa11ae99628dc2671d410e239b8: four additive paths (NODE-001 report/manifest, test_node_authority_boundary.py and +3 workflow lines). Re-read both DB-004C source/test blobs, exact unchanged. New node test blob 7f94959cbe2cfab130f5ef3f081e3775553afaf0 and report ef5f2a5327d754bee7f5cbfc8124735adbeadd83 characterize nonconversion of owner samples to fixture appointment, not concurrent pagination; report explicitly preserves owner reviews. Research independently returned e9c2968d517bc04613cf1ebd89154821f5b9a6cc (review/CI exception reported, no acceptance asserted). No shared repin; no claim newer central CI is terminal. Exact authorized DB-004C evidence remains the review basis.

## 2. Concrete field/source delta (READ-01C is the reference)

Accept exact selected model identity/revision tuple, sealed snapshot membership and existing resolver reuse (source L113–140,199–207). SQL joins appointed (model_id, revision, revision_digest), tests membership and recorded cutoff, compares the full exact resolved tuple internally, then projects a small closed set. Internal full snapshot membership is not serialized outward. Historical resolution is distinct from current documentary disposition. The independently supplied fixture appointment is trusted relative to caller requests, but setup_sources reads its snapshot pins and member tuples from the fixture database itself (tests L47–53,75–79). This does not independently establish a real trusted expected pin, signed appointment or independent currentness. Existing B.3 golden/parity and owner proof remain separate.

The seven returned registry item fields are key, label, revision, classification, current_documentary_state, artifact_coverage, execution_eligible. The first two are approved synthetic appointment aliases/labels, not canonical model ID/name/slug or publication metadata. Revision is only a number: private exact snapshot/digest/URL/model identity are withheld. Classification is versioned scope, not remaining architecture facets. Artifact coverage always not_established; execution_eligible always false. Do not construct ModelRef, public link, eligibility or scientific claim from this output. No proof/full export or partial-proof format.

OK total is computed over the authorized filtered projected set, not whole catalog/snapshot. Complete authorized empty selection with existing recorded anchor can be zero even if other members exist. UNAVAILABLE lacks a total. Source completeness is supplied synthetically. Search/sort uses only approved labels; no taxonomy facets/autocomplete/profile/evidence search. Do not merge the documentary seed's counts.

Current_documentary_state is observed within the read-only repeatable-read SQL transaction snapshot, not independently witnessed current state at response time. B.2 model_revision_status collapses two flags by precedence (identity_retired, revision_withdrawn, recorded; B.2 L202–209). Fixture creates both alpha withdrawal and identity retirement, then tests old revision's identity_retired; no withdrawal-only projection through this boundary or distinct simultaneous facts tested. Historical alpha revisions 1/2 still resolve. Authority recheck does not requery documentary state. No disclosed selection/observation time or exact displayed provenance. Central owner must decide safe scoped provenance and observed/current semantics before UI integration, not automatically broaden disclosure.

All three model revisions in reused B.3 setup have empty artifact_refs. Fixed unknown coverage and withheld proof are intentional. No nonempty sealed assertion set, same-file/digest across phases, source/paper/dataset link, manifest closure, expected pins, byte observations, license/rights/loader gates or independent execution inspected through this candidate. Existing B.2/Knowledge/CUST evidence remains unchanged, not promoted. All 22 READ-01C groups remain reference; this is a narrow subset, not a new schema. Direct role denial is actual disposable SQL (four queries x three ordinary roles), not production permission/security acceptance. No HTTP, browser, client filtering, cache, real authentication, DLP, telemetry, independent witness, actual tenant scope or provider qualification.

## 3. N01–N18 evidence delta

B = bounded central test evidence, P = partial/negative-only, F = newly reproduced residual. None qualifies the complete real owner case. Test line ranges refer to exact test file; source references explicitly indicated.

| Case | Central evidence reviewed | Residual |
|---|---|---|
| N01 B | L112–121 unauthorized, absent/hidden detail, zero source calls. | Actual transport timing/error uniformity, actual auth, malformed/git end-to-end handling not qualified; underlying B.3 rejects unbound git. |
| N02 B | L112–121 wrong purpose/scope/recipient/domain; L290–298 ordinary-role denial. | Fixture appointment, not real IAM/CMS/tenant. |
| N03 P | L123–132 allowed member same list/total with hidden member; private fields denied. | No facets/autocomplete, multi-page hidden-set comparison or HTTP timing. |
| N04 B | L134–150 old/new exact, wrong anchor/tuple/URL unavailable, latest rejected; inherited B.3 golden. | Real independently pinned selection/cutover separate. |
| N05 P | L152–160 same-family distinct members, cross-member digest refused. | No nonempty slot/component/file/phase association or duplicate filename test. |
| N06 P | L134–150 old alpha resolves while retired, successor exact; original B.3 lifecycle preserved. | Current flags collapse; withdrawal-only and versioned label not exercised; no displayed provenance. |
| N07 B | L162–172 complete empty anchor zero, missing/incomplete unavailable, coverage unknown. | Scope completeness synthetic; no actual file/rights or explicit empty assertion inventory projection. |
| N08 P | L162–183 no digest search, proof or raw fields. | No actual declared sizes/hashes/rights/byte observations projected. |
| N09 P | L174–183 proof/export denied, no raw strings in selected summaries. | No redacted proof verifier or actual full export authority. |
| N10 P | L185–197 injected loss/epoch/restore/expiry mid-read denied. | Sampled appointment equality only, not durable independent witness, continuous mediation or real restore. |
| N11 F | L199–223 cross-principal/query/epoch, sequential replay and saturated cap. | **F01/F02**: concurrent duplicate consumption, capacity breach, expired/revoked abandoned tokens block new pagination. |
| N12 P | L174–183 fixed synthetic fields, generic export denied. | Not DLP; synthetic label alone not proof, no real URL/log/telemetry/cache/client qualification. |
| N13 P | L225–230 old cutoff/latest denied; source L114–135 recorded cutoff. | No controlled in-between recorded-time lifecycle or qualified clock; current status not historical status. |
| N14 P | L232–237 reject cross-owner join/run/publication, no lookup. | No exact scientific association, metrics or independent reproducibility claim. |
| N15 P | L232–237 publication intent/CMS role refused. | No actual CMS delivery/revocation/index test, separate owner. |
| N16 B | L174–183 raw/RPC/locator/digest denied; L290–298 actual SQL role denial. | No HTTP/browser/credential exposure or DB04 grant/transport adoption. |
| N17 B | L239–250 injected timeout, partial selection, concurrent authority loss unavailable/denied. | Not provider timeout; F02 affects pagination availability, no false zero observed. |
| N18 P | L232–237 nonfixture mode/cross-owner use rejected. | Synthetic prefix/labels not real identity/rights evidence; no actual import/authority. |

## 4. New reproduced findings (local Python, not PostgreSQL)

Executed exact source slices L22–82 (constants/Entry/Appointment/live) and L184–309 (project/Boundary) of pinned central blob in a temporary local Python process. Length and FNV-1a 32-bit transfer checks matched connector-observed bytes: 2611/a29ce107 and 6395/376fc3ae (ASCII, LF with trailing newline). This is a transfer check, not a cryptographic authority. No edits to slices; no import of central SQL runner, database connection, network or credentials. Only inherited assertion/fixture guard and Source.read replaced with local doubles. Source double returns exact closed synthetic row shape; threading barrier controls interleaving. This tests the in-process Python boundary, not PostgreSQL correctness, security, transaction behavior or deployed endpoint.

### F01 — concurrent one-use violation and capacity breach (N11)

Source L273–279 retrieves binding without reservation; L284–288 can block; L293–296 rechecks appointment and digest but not whether cursor remains unconsumed. L305 silently pops absent token with default None; L308 stores successor. L300 cap check skipped for existing cursor. Two concurrent requests with same authorized principal/appointment/query can obtain the same binding before either consumes it.

Actual reproduction: issue 32 initial tokens over three-member synthetic complete selection, limit=1. Use two-thread barrier in Source.read (after cursor binding lookup). Both read page two using same token. Ten repetitions with fresh independent Boundary instances. **10/10 reproduced two OK responses for the same second item, distinct usable successor tokens and len(cursors)=33 > MAX_CURSORS=32.** Original token subsequently DENIED. No hidden row/authority escalation observed: same authorized principal and selection. Existing sequential replay acceptance is valid but does not prove concurrent one-use/capacity. No deployed exploit claim.

Central acceptance requested: atomic reserve/consume of one bound cursor and account for successor capacity, explicit failure/retry behavior; do not hold global lock across unrelated I/O. Same-token contention with three members and at capacity, concurrent initial allocation, replay after success/failure, authority/epoch change during reservation and digest change. At most one successful consumption and invariant <=32; no stale successor or authority leak. Alternatively explicitly scope a deliberately single-threaded lab guarantee and prohibit concurrent use before transport. No owner-local implementation.

### F02 — abandoned expired/revoked cursors retain capacity (N10/N11/N17)

Source L242–244 denies absent/expired appointment immediately; L276–278 denies mismatched binding; L295–296 denies changed digest; only L305 pops consumed token. No reclaim for abandoned/no-longer-current bindings. Capacity is process-wide. Existing test L219–221 manually saturates dictionary and expects unavailable but does not exercise recovery.

Actual reproduction: issue 32 distinct unconsumed tokens normally via limit=1. Mark old appointment expired; reading its token DENIED, length still 32. Revoke that principal; supply distinct freshly appointed synthetic principal/new epoch. **32/32 stale bindings retained; 3/3 fresh paginated lists UNAVAILABLE**, unpaginated list (limit=8) and exact authorized detail OK. No disclosure observed; capacity recovery/availability across fixture scopes and retention of principal/appointment references. Not a real service outage.

Central acceptance requested: define lifetime and bounded reclaim of expired/revoked/abandoned cursors without reauthorizing old tokens or leaking status of other scopes. Exercise expiry/revocation without consumption, fresh allocation after safe reclaim, source/digest failure and valid retry policy, cap enforcement, no token reuse or retention beyond defined lifetime. If intentionally single bounded request lab, document limitation; withhold operational pagination acceptance. Do not introduce second cursor/identity service.

### Local positive controls

Exact allowed detail OK total=1; out-of-scope detail DENIED with zero source calls. Sequential replay after success DENIED. Changed projected row digest on next page DENIED. Mid-detail authority loss DENIED. Complete scoped empty OK total=0; absent scoped detail DENIED. Local source-double controls, not additional actual SQL acceptance. Existing 15 central methods retain their bounded PASS; no complete N-case promotion.

## 5. Reproduction recipe for regia (not executable repository addition)

From authorized checkout of exact central commit, verify Git blob and extract slices:
```sh
git rev-parse fce75a11349d28f49d1beae44edfc570a8a96ff1:database/tests/wam_db_004c/governed_read.py
git show fce75a11349d28f49d1beae44edfc570a8a96ff1:database/tests/wam_db_004c/governed_read.py > governed_read.review.txt
sed -n '22,82p' governed_read.review.txt > segment1.py
sed -n '184,309p' governed_read.review.txt > segment2.py
```
For a disposable local Python review, import dataclass/replace, datetime, Path, ThreadPoolExecutor, Barrier, hashlib/json/re/secrets/subprocess/time. Provide need(ok,message) raising ValueError if not ok; no-op require_disposable ONLY for these extracted slices with no SQL runner or connection; verify the two slice length/FNV checks above before exec(compile(slice,...),globals()). Use three entries with alias fixture:a/b/c, label Fixture a/b/c, tuple (wam:fixture-a/b/c,1,sha256:<64 hex chars>,https://worldactionmodels.org/models/fixture-a/b/c/), anchor sha256:<64 hex chars>, timezone-qualified as_of, true complete, positive epoch and future monotonic expiry; authority callback maps distinct principal objects to exact Appointment. Source double returns {"anchor":True,"rows":[{"alias":e.alias,"resolved":{"model_id":e.ref[0],"registry_revision":g.anchor,"canonical_url":e.ref[3],"model_revision":e.ref[1],"revision_digest":e.ref[2]},"scope":"core","documentary_state":"recorded"} for e in entries]}; optionally wait on a two-thread Barrier after preparing rows, before returning. Use matching fixture-only registry list request for scope/purpose/recipient/selection and limit=1. Actual exercised assertions:
```python
# p, g, grants, source, boundary: fresh synthetic principal/appointment/map,
# source double, exact extracted Boundary(grants.get, source).
# req(g, **changes) produces the matching fixed fixture-only request.
tokens = [boundary.read(p, req(g, limit=1))["next"] for _ in range(32)]
assert len(set(tokens)) == len(boundary.cursors) == 32
source.barrier = Barrier(2)
with ThreadPoolExecutor(max_workers=2) as pool:
    fs = [pool.submit(boundary.read, p, req(g, limit=1, cursor=tokens[0]))
          for _ in range(2)]
    results = [f.result(timeout=10) for f in fs]
source.barrier = None
assert [r["status"] for r in results] == ["OK", "OK"]
assert [r["items"][0]["key"] for r in results] == ["fixture:b", "fixture:b"]
assert len({r["next"] for r in results}) == 2
assert all(r["next"] in boundary.cursors for r in results)
assert len(boundary.cursors) == 33
assert boundary.read(p, req(g, limit=1, cursor=tokens[0])) == DENIED

# F02: reset to fresh boundary/map, issue another 32 tokens normally.
grants[p] = replace(g, expires_ns=time.monotonic_ns()-1)
assert boundary.read(p, req(g, limit=1, cursor=tokens[0])) == DENIED
assert len(boundary.cursors) == 32
grants.pop(p)
new = object()
# fresh is a newly constructed Appointment with future expiry,
# subject fixture:fresh and epoch 2; same permitted fixture records.
grants[new] = fresh
for _ in range(3):
    assert boundary.read(new, req(fresh, limit=1)) == UNAVAILABLE
assert len(boundary.cursors) == 32
assert boundary.read(new, req(fresh, limit=8))["status"] == "OK"
assert boundary.read(new, req(fresh, operation="detail", key="fixture:a"))["status"] == "OK"
```
This recipe summarizes the actual temporary harness; assertions characterize current defective outcomes, NOT desired conformance PASS. After a central correction assert desired safety/liveness invariants in existing central tests. No second lab engine.

## 6. Return to regia, shared boundary

F01/F02 central owner to decide concurrency/retention guarantees, correct or explicitly narrow fixture scope, extend existing central tests. Provenance/lifecycle: approve exact scoped selection/observation context, withdrawal-only versus retirement, intermediate cutoff, independent authority/currentness and transport before Explorer integration. Manifest/proof: nonempty sealed artifact-to-profile/phase/file/rights and disclosure remain R3/R4 unresolved, reuse existing owner evidence and CUST without invented tables, rights or pins. R1 canonical cutover and G10 commissioning separate HOLD; R5 CMS/Research/Execution disclosure independent.

One distinct owner-local increment requested (SYNC-06 1/3 pending regia recognition); STOP at shared boundary. No further increment, interface or integration until central reconciliation. Seven families/15 profiles HOLD; no real records, acquisition, rights, provider operation, contact, spending, publication, indexing, merge or deployment. One review document only; all previous sources, READ-01C, preview, fixtures, validators, workflows, contracts and historical pins unchanged. Existing Knowledge CI is regression only, not execution of inline recipe or real authorization acceptance.
