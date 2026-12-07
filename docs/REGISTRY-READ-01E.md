# WAM-KNOW-READ-01E — DB-004C.1 Correction & Pre-source Currentness Review

User-authorized continuation until next coordination boundary. [READ-01D acceptance (1/3)](https://github.com/OpenRGD/worldactionmodels.org/pull/9#issuecomment-7480798830), [DB-004C.1 owner handoff](https://github.com/OpenRGD/worldactionmodels.org/pull/9#issuecomment-7481265621), [exact-head gate closure](https://github.com/OpenRGD/worldactionmodels.org/pull/9#issuecomment-7481276599). One distinct review of corrected existing candidate, no new engine, contract, adapter, catalog, authority, API, database or production change. Request recognition of SYNC-06 2/3 on actual new evidence; STOP_PENDING_REGIA at shared boundary. Do not advance to 3/3 or reset without another explicit central scope and evidence.

## 1. Exact source and acceptance

Knowledge parent 882f2795b9c3775ae582a16bb6144b651472c038, READ-01D blob 3cf804c3163a8562db37e84a3a6e26f8a9e9c791. Central DB-004C.1 exact head 79d46584bdb730843b31b5b8e313187ccefc2313, parent bfff198acbe203d4ebb7b35b6ddf985937f888f0. Reviewed [source](https://github.com/italiarobotica/italiarobotica/blob/79d46584bdb730843b31b5b8e313187ccefc2313/database/tests/wam_db_004c/governed_read.py) af91a32e2105b65ebbba3f3da3e52b60f3006c99, [tests](https://github.com/italiarobotica/italiarobotica/blob/79d46584bdb730843b31b5b8e313187ccefc2313/database/tests/wam_db_004c/test_governed_read.py) 1dd9187ea2aefe7e80f2cf63e5cb1d3cae1d2bef, [manifest](https://github.com/italiarobotica/italiarobotica/blob/79d46584bdb730843b31b5b8e313187ccefc2313/docs/operations/WAM-DB-004C.1-conformance.json) a8cbd90c50f3cc2df682e218a756b4197ad44102, report 2302113606337b3e9ba1d7396b2a2a17ee8d8283. Seven central changed paths; existing Boundary corrected in place; no owner SQL or workflow change relative to exact parent. Four explicit previous/current supersessions and 11 local pins checked against complete Git tree, all exact. Historical manifests unchanged.

Independently checked workflow metadata: [shared DB 47814752271](https://github.com/italiarobotica/italiarobotica/actions/runs/47814752271), [Research SQL 47814752341](https://github.com/italiarobotica/italiarobotica/actions/runs/47814752341), [Web 47814752266](https://github.com/italiarobotica/italiarobotica/actions/runs/47814752266) SUCCESS; all six shared jobs SUCCESS including [private metadata 146613950316](https://github.com/italiarobotica/italiarobotica/actions/runs/47814752271/job/146613950316). Central [acceptance](https://github.com/italiarobotica/italiarobotica/pull/21#issuecomment-7481258377) reports 23/23 methods in 8.620s (15 prior +8 new), four node and four enrollment methods. Reviewed actual test methods, not a local replay of PostgreSQL or independent log decoding. Central concurrency tests use three actual Research protocol rows; old Registry fixture has only two distinct models in one snapshot. Do not call the new local registry source-double tests actual PostgreSQL acceptance.

Complete recursive Git trees: 17/17 inherited groups, 40/40 copies exact, 11/11 central local manifest pins and 4/4 current supersession entries exact, seed eed4fb698fe8c9783580b9427bc683f169d4dfd8 unchanged. Observed Research e9c2968d517bc04613cf1ebd89154821f5b9a6cc, Execution 9ce6fe9e3e933ef7eb3ee81bed64cf84779fef5c, separate CMS 6ceee3060613a8e7b0219d2759f39507f3812bd4. No independent new acceptance or counter claim for other owners; no repin. Central workflow blob 4ba0baa0e3b9e9fc47fae8b3b246ea845f1ab002 unchanged by DB-004C.1 itself.

## 2. F01/F02 corrected within single trusted process

| Prior finding | Exact correction / acceptance | Owner disposition |
|---|---|---|
| F01 same cursor duplicated, cap 33/32 | Source L301–310 reserve exact principal object/appointment/query under lock before source; L318–349 exact reservation identity and digest, atomic consume and successor/cap commit; L409–412 discard on failure. Central tests L305–355 ten full-cap contentions, concurrent initial allocation at cap-1 and other read controls. | Bounded correction accepted. No claim of multiprocess, transport, global authority or DoS guarantee. |
| F02 abandoned expired/revoked tokens retain cap | L278–299 bounded lazy expiry and independently sampled reclaim; L332–336 absolute inherited deadline; L312–316 exact reservation discard. Central tests L357–394 four reclaim modes, deadline/no renewal/collision, L396–452 failure and in-flight reclaim/no resurrection. | Bounded correction accepted. Idle retention until valid read, shared capacity/timing, callback wall time and probabilistic token uniqueness remain documented limitations. |

Actual distinct local verification: loaded exact central source slices L23–87 (constants/Entry/Appointment/live) and L192–412 (expected_target_count/project/_Cursor/Boundary), transferred through connector text and checked ASCII LF length/FNV-1a fingerprints 2930/330309b1 and 10402/2a0d03fb before execution. No edits to those slices. Raw Git download unavailable in this container; transfer checks are for accidental corruption, not cryptographic authority. Only in-memory fixture Source.read, need and disposable guard substituted; SQL runner not loaded. Actual Python probe with three selected Registry entries, same source shape, no network/credentials/DB:
- F01 10/10 controlled full-cap same-token contentions: exactly one OK and one DENIED before source, one successor, cap 32; replay denied; third page OK and frees slot to 31.
- F02 4/4 modes (cursor TTL, appointment expiry, revocation, epoch): all 32 old tokens removed, fresh authorized list OK with one new slot, old replay denied.
- These independent registry-path checks supplement central actual-SQL Research contentions; do not extend the central operational scope. R3/R4 manifest/rights/proof, exact source trust and provenance from READ-01D remain held. Registry projection and SQL field set unchanged; whole_protocol/target count correction belongs to Research owner.

## 3. F03 — currentness before source after cross-scope reclaim

New bounded finding linked to READ-01C N10/N17 and the original scope-before-lookup obligation. Source L351–354 samples caller once; validates request; L383 calls _reclaim(principal,g), which can sample another principal's authority outside lock (L283–299). After that external call, an initial list/detail uses original g at L397 without a fresh authority sample or even a local expiry check. A continuation uses _reserve, which checks live(g) (local expiry, L305–306), but not a fresh appointment sample. Currentness sampled at L406–407 prevents return of a stale response if the change persists; it does not prevent stale source invocation. This finding is about ordering after an added callback boundary, not a claim that continuous authorization is possible or already promised by the single-process lab.

Actual local source-double probe: create two independent principals with valid synthetic Registry appointments, three exact selected member tuples each; other principal has one unconsumed token. Initial caller authority valid; when _reclaim requests the other principal's authority, deterministic callback either advances the injected monotonic clock to caller's exact exclusive expiry (5s appointment, within 30s cap), revokes the caller, or changes caller epoch. Exercise valid list, detail and matching continuation, each on fresh isolated map. Source logs calls and live(g); grant map verifies revocation/epoch. Results:

| Change during other-principal reclaim | Initial list | Exact detail | Matching continuation |
|---|---|---|---|
| Caller expiry | 1 stale source call / DENIED | 1 stale source call / DENIED | 0 calls / DENIED |
| Caller revocation | 1 stale source call / DENIED | 1 stale source call / DENIED | 1 stale source call / DENIED |
| Caller epoch changes | 1 stale source call / DENIED | 1 stale source call / DENIED | 1 stale source call / DENIED |

**8/9 source invocations after the change; all 9 final responses DENIED; zero resulting cursor bindings for affected principal.** Expired continuation denied before source (positive control, deadline and reservation guards). In expiry cases with source invocation, source observed live(g)=False at exclusive expiry. In revocation/epoch cases the old g is locally unexpired, but independently supplied grant has already changed before source. This is not disclosure, unauthorized real database access, an actual outage or a production exploit. The source double does not run SQL. It concretely distinguishes post-source response denial from pre-source authorization ordering; do not turn documented sampled authority into a stronger claim.

Proposed central follow-up, not a Knowledge implementation: after cleanup and any blocking authority call, re-sample exact caller appointment and verify freshness immediately before starting protected source work, including matching reservation validity/expiry where applicable. Deny without source work when already expired/revoked/changed. Preserve short cursor-lock critical sections, no authority callbacks/SQL under lock, matching-attempt consume/failure semantics, no reinsert. Explicitly decide whether/when global reclaim must happen on detail, unpaginated list, invalid continuation and incomplete scope; the known cross-scope callback latency/timing issue is not newly qualified by this review. A new sample cannot solve revocation during subsequent I/O or distributed/continuous authority: retain post-read recheck and existing independent witness HOLD. Add deterministic change-during-reclaim negative control to existing central lab, source-call counter 0 for pre-source invalidation, no stale successor, fresh scope can continue. Retain all F01/F02 tests. No second auth or cursor service.

## 4. F03 reproduction recipe (review only, no executable repo addition)

From authorized checkout, verify full Git blob af91a32e2105b65ebbba3f3da3e52b60f3006c99. Extract sed -n '23,87p' and '192,412p' from exact central governed_read.py to local segment files, verify lengths/FNV above, then exec unchanged slices into a namespace with dataclass/replace, datetime, hashlib, json, re, secrets, threading, time; define need(ok,msg) raising ValueError and no-op require_disposable ONLY with no SQL runner/import. Use a fake monotonic_ns controlled by ticks=[1000000000]; grant expiration > ticks, three entries 'fixture:a/b/c', labels 'Fixture a/b/c', refs (wam:fixture-a/b/c,1,sha256:<64 hex>,https://worldactionmodels.org/models/fixture-a/b/c/), anchor sha256:<64 hex>, fixed ISO as_of, complete true, epoch=1, restore-incarnation fixture:restore-1. Authority map keyed by two distinct object() principals p/q. Source double returns exact closed matched row shape with alias, resolved={model_id,registry_revision,canonical_url,model_revision,revision_digest}, scope='core', documentary_state='recorded'; counts calls, records live(g) before return. req(g,**changes) uses exact fixture-only registry scope/purpose/recipient/selection and operation=list. Actual critical probe sequence (fresh map/source/boundary per case):

```python
# g = caller appointment, h = other appointment; both valid at entry.
if mode == "expiry":
    g = replace(g, expires_ns=ticks[0] + 5_000_000_000)
    grants[p] = g
assert boundary.read(q, req(h, limit=1))["next"]
if op == "continuation":
    own_token = boundary.read(p, req(g, limit=1))["next"]
    assert own_token
changed = [False]
def authority(principal):
    if principal is q and not changed[0]:
        changed[0] = True
        if mode == "expiry":
            ticks[0] = g.expires_ns
        elif mode == "revocation":
            grants.pop(p)
        else:
            grants[p] = replace(g, policy_epoch=2)
    return grants.get(principal)
boundary.authority = authority
before = len(source.calls)
args = ({} if op == "list" else
        {"operation":"detail","key":"fixture:a"} if op == "detail" else
        {"limit":1,"cursor":own_token})
assert boundary.read(p, req(g, **args)) == DENIED
assert changed[0]
assert not any(c.principal is p for c in boundary.cursors.values())
expected = 0 if op == "continuation" and mode == "expiry" else 1
assert len(source.calls) - before == expected
```

Actual tests repeated after tightening expiry to 5s within the cap and asserting absence of affected-principal cursor records; same results. Assertions characterize current behavior, not desired future conformance. Central successor should assert desired zero stale source calls. No local SQL or implementation change.

## 5. Return at shared boundary

F01/F02 bounded correction accepted, N11 still not full real transport/multiprocess/authority acceptance. F03 demonstrated distinct pre-source ordering residual; central disposition required. N10/N17 retain bounded/partial evidence, no complete N-case promotion. Exact historical snapshot/source fields, documentary lifecycle timing, independent authority, nonempty sealed artifacts/profile/phase/file/rights and disclosure gaps from READ-01C/D remain unchanged. No seed/model admission, all 7 families/15 profiles HOLD; G10, real authority, acquisition, provider operation, rights, publication, deployment and release HOLD.

One added review document only, no program/test/workflow/contract/source edit. Knowledge regression CI verifies unchanged existing suite, not this inline local probe. Request 2/3 recognition on new evidence and STOP_PENDING_REGIA, no fourth/third unauthorized increment, no sync reset. Next distinct development only after actual central correction or explicit scoped handoff.
