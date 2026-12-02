# Independent repository charter

Role: Scientific knowledge. Canonical host: `https://worldactionmodels.org`.

Owns registry.json, model IDs and the ModelRef draft schema. Published /registry.json is a generated copy of this source. No run evidence or original model architecture authority. Schema changes require a new explicit version and consumer review.

## Ecosystem boundaries

WorldActionModel.org owns original research; WorldActionModels.org owns general definitions, taxonomy and model records; wam.run owns execution documentation and run evidence. OpenRGD owns robot interfaces and actuation authority, Chronograf owns cognitive research, Italia Robotica owns physical embodiment. No implicit endorsement, authority transfer or runtime dependency.

## Lifecycle

Independent CI, build, deployment, tags and rollback. Other domains may be offline without blocking this site's build. The local presentation scaffold may evolve independently. Any future common library must be separately released, explicitly pinned and replaceable. Do not copy domain logic or source data across repositories. A future CMS integration must consume a publication-scoped contract; no shared filesystem or coupled deployment.

The ModelRef/RunEvidence contracts remain drafts, not an accepted ABI. No authorization follows from a model record or research claim. All three applications remain non-indexable until individually approved.
