# Draft — Parvulus authors and maintainers

**UNSENT · FOR REGIA REVIEW ONLY.** Recipient identity, official contact channel, sender identity and final wording require explicit approval. This file is a draft, not correspondence, a support ticket, an agreement or an acquisition request.

**Proposed subject:** Parvulus action-only LIBERO — exact weight release, reproduction code and text-conditioning provenance

Dear Parvulus authors and maintainers,

We are preparing an independent documentary review of World Action Model research and are assessing whether an eventual controlled offline evaluation of the action-only LIBERO policy would be reproducible. Thank you for making the research and reproduction code available.

We are using the [Git source at commit f4aaecaf34d9da395494d40ffce9439f3cff8124](https://github.com/aasivas/Parvulus/tree/f4aaecaf34d9da395494d40ffce9439f3cff8124) as a documentary reference. Its project page links to [the Hugging Face model repository](https://huggingface.co/aasivas/Parvulus). We could consult the Git sources, but our public metadata retrieval did not return the exact immutable Hugging Face distribution tree. We have not downloaded any weights or run the model.

**PV-01 — Exact action-only release.** Could you identify the immutable Hugging Face release revision and the action-only checkpoint intended for LIBERO? Indexed metadata mentions `parvulus.safetensors` and an alias `model.safetensors`. Please confirm the actual paths, formats, roles, exact integer byte lengths and SHA-256 values, and whether the alias contains exactly the same bytes. We are interested only in the action-only distribution; full/auxiliary modes should be identified separately, not selected by implication. If the names or indexed information are outdated, please correct them.

**PV-02 — Code-to-distribution correspondence.** The pinned Git CLI describes `step_80000.pt` and the `ParvulusPolicy` wrapper, while the indexed distribution description refers to Safetensors and `ParvulusInference`. Could you identify the exact compatible source/entrypoint revision and, if a conversion was performed, its input checkpoint identity, conversion code/configuration and output identity? Please clarify selected EMA/state-dict keys, intentional exclusions of auxiliary parameters and the mapping to the action-only architecture. A release manifest or existing reproducibility note is sufficient; we do not assume the .pt and Safetensors files are equivalent.

**PV-03 — Text conditioning and required files.** Please identify the exact distribution `config.json`, `action_scale.json`, and other mandatory inference files with immutable references, integer sizes and SHA-256 declarations. The Git code requests `google-t5/t5-small` at revision `df1b051c49625cf57a3d0d8d3863ed4d13564fe4`; we found a publisher declaration for `model.safetensors` of 242043056 bytes and SHA-256 `bd944e5f1b3ad9b70dd9d00010a517059e19265671076b8b0a4a58d9491842bc`. Is that the intended encoder format/revision, and can you identify the exact tokenizer/config assets (`config.json`, `spiece.model`, `tokenizer.json`, `tokenizer_config.json`) or other required dependencies through authoritative release-pinned references? Please clarify where the learned 512-to-256 projection is stored and how it is tied to the exact policy weights. We also noticed the Git projected-embedding cache; if you have documentation of its derivation, exact task-key coverage and compatibility with the trained projection, please point us to it. We do not assume it replaces T5 or request cache contents. Any cache-only mode would be a separate future comparison.

**PV-04 — Offline loading and reported evaluation.** Which exact supported loader, effective configuration and runtime/dependency versions correspond to the action-only bundle, including camera preprocessing, action scale, chunk/replan, ODE/KV settings and reset/noise handling? Is a local-only, bounded Safetensors loading path available with exact tensor correspondence and no silent checkpoint, scale or text fallback? Please also clarify which checkpoint/loader/initial-state/evaluator protocol the published results refer to. The pinned Git script defaults to 10 trials per task across the four LIBERO suites; the search-index description mentions a different evaluation count. We would appreciate clarification rather than assuming these are equivalent. No new run or data is requested.

**PV-05 — License scope.** Could you point to the exact license text or version-bound declaration for the distributed action-only weights, inference code, configuration, normalization and any derived text cache? The Git repository has an Apache-2.0 license, and the indexed distribution also mentions Apache-2.0; we have not independently established the latter at an immutable release. Please distinguish any separate upstream dependency terms, restrictions on organizational/commercial research, internal retention, conversion, publication of evaluation results and redistribution. We are not seeking a blanket grant or an exception.

A compact text manifest or immutable public source links addressing the numbered questions would be very helpful. For each file, please distinguish its repository and exact revision, path, role/format, integer length, SHA-256 of file bytes, and source of that declaration; explicitly mark anything unknown or not distributable. Please do not send model binaries, private training material, credentials or gated download links.

Thank you for your help.

Kind regards,

[Authorized sender / organization — to be confirmed by regia]
