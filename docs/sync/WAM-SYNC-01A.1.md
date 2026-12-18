# WAM-SYNC-01A.1 — Knowledge branch consolidation

Status: technical integration candidate only. Regia consolidation, not owner approval, release, scientific admission or publication. The two former Knowledge development stacks share the same main base and have no overlapping changed files. Preserve all original commits, not a squash or rewritten history.

## Inputs and result

- main: 12510298aefac7010b3e4c40802d481c12f15fad
- Identity/source audit tip (#3, containing #2): 56d47f231f711a568ffac6f90bcdf9343d111269
- Snapshot/revision proof/disclosure tip (#5, containing #1 and #4): 2d248066ff0e85f277642196da4ca89f31f447a5
- Frozen ModelRef owner commit (#1): c4be8c6201a38928bc9d27b2dd6778d4dcae061a.
- Owner content proof commit (#4): dbee1c7205878fb93b6e9595ac5125a4135b2f91.
- Owner disclosure commit (#5): 2d248066ff0e85f277642196da4ca89f31f447a5.

Merge commit uses both immutable tip parents. Its tree is the exact union: 10 paths from source audit / identity, 15 from contracts, no overlap or deletion; all inherited file bytes except the workflow are pinned in WAM-SYNC-01A.1-pins.json. The only modified inherited file is the foundation workflow, which gains a local checkpoint acceptance step after the existing npm test. The two original test entrypoints remain exact: scripts/test.mjs runs the site validator, source audit and identity tests; scripts/validate.py runs the frozen snapshot, revision proof (Python and Node) and disclosure tests. No new dependencies, no new verification engine, no alternate wire format. The existing public registry seed, website builder, policy and six consumer-pinned files stay byte-identical. All seven candidates remain HOLD; VPP2 and AVDC are related-only, not admitted. No audit/contract data is copied into dist. This checkpoint check binds historical reviewed bytes; later intentional changes must review and supersede the corresponding checkpoint pin rather than silently updating it.

## Canonical responsibility after consolidation

Knowledge owns scientific identity, taxonomy, source audit, immutable registry revisions, artifact assertions, snapshot and the candidate full revision content proof. The private SQL verifier remains an independent conformance oracle, not a second owner API. The disclosure candidate is synthetic only; no real redistribution or transport. wam.run owns its evidence binding, trust and run receipt lifecycle, and may consume a separately reviewed exact owner export in SYNC-01A.3. Research owns original hypotheses and experiment methodology. Shared database DDL and migrations are coordinated by regia. No changes to those repos or pins in SYNC-01A.1; no consumer repin required for the unchanged historical commits. Prior draft PR closures (if performed after integrated CI and unchanged review state) mean superseded for review, not approved or merged. Retain all source branches and exact historical pins.

## Outstanding gates

SYNC-01A.2 consolidate shared database #19/#20 without changing accepted source inputs; SYNC-01A.3 connect complete owner export to consumer verification and receipt replay; SYNC-01A.4 reconcile end-to-end size limits; SYNC-01A.5 multi-hypothesis study data model. No real admission, authenticated authority, license clearance, migration, production deployment, DNS or indexing changes. Full integration and owner acceptance remain open. No cross-repository build dependency. Do not start a parallel change to export, signature, envelope or receipt contracts while regia is reconciling these interfaces.
