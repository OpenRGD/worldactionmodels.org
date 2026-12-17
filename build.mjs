import {site,esc} from './site.mjs';
const config = {
  "key": "knowledge",
  "nav": [
    [
      "/what-is-a-world-action-model/",
      "Guide"
    ],
    [
      "/taxonomy/",
      "Taxonomy"
    ],
    [
      "/models/",
      "Models"
    ],
    [
      "/research/",
      "Literature"
    ],
    [
      "/methodology/",
      "Methodology"
    ],
    [
      "/articles/",
      "Articles"
    ]
  ],
  "home": {
    "title": "World Action Models (WAMs): Guide, Taxonomy & Evidence",
    "desc": "Understand World Action Models, world models and VLA policies. Explore architecture, predictive action selection and evidence-based comparisons for robot learning.",
    "eyebrow": "KNOWLEDGE · SCIENTIFIC REFERENCE",
    "headline": "World Action Models",
    "lead": "Understand how robots can learn to anticipate what happens next, and when prediction actually contributes to action. A mechanism-first reference for world models, vision-language-action (VLA) policies and predictive decision systems.",
    "cta": [
      [
        "/what-is-a-world-action-model/",
        "Start with the guide"
      ],
      [
        "/taxonomy/",
        "Explore the taxonomy"
      ]
    ],
    "status": "Reference edition · v0.1",
    "boundary": "An editorial framework, not a performance ranking. Model records and long-form manuscripts require separate review and publication approval.",
    "diagram": [
      "Define",
      "Classify",
      "Compare"
    ],
    "section": "Find the right starting point",
    "cards": [
      [
        "/what-is-a-world-action-model/",
        "What is a World Action Model?",
        "Start with the distinction between predicting an outcome, choosing an action and using a prediction during training."
      ],
      [
        "/taxonomy/",
        "Architecture taxonomy",
        "Trace the computation from observation to action: representation, coupling, training and inference."
      ],
      [
        "/methodology/",
        "Comparison and evidence",
        "Learn which differences in task, data, compute and reporting change what a comparison can establish."
      ],
      [
        "/research/",
        "Scientific literature",
        "Follow selected original works and learn how to interpret paper versions, claims and benchmark context."
      ],
      [
        "/models/",
        "Model registry",
        "Understand how a future record will identify a model, its revision, dependencies and evidence."
      ],
      [
        "/articles/",
        "Articles and analysis",
        "Explore the planned editorial series on definitions, model landscape and reproducibility."
      ]
    ],
    "orientation": [
      [
        "What makes a predictive action system different?",
        [
          "A world model describes possible changes in an environment. A policy decides what to do. In a predictive action system, an estimate of the future may guide that decision directly: for example, by conditioning a decoder, connecting visual and action representations, or assessing alternatives. The term World Action Model is used differently across papers; our working definition focuses on the role of prediction in the action path rather than a model's name.",
          "Training with a prediction objective and generating a future during inference are separate design choices. A policy may benefit from future-related training yet act without producing a future representation at deployment. Conversely, an action-conditioned simulator can predict outcomes without choosing an action. Our taxonomy keeps these cases distinct."
        ],
        [
          [
            "/what-is-a-world-action-model/",
            "Read the introductory guide"
          ],
          [
            "/taxonomy/",
            "Explore architecture dimensions"
          ]
        ]
      ],
      [
        "How to compare evidence, not labels",
        [
          "An impressive video does not establish a robot's task success. A success percentage needs a task suite, denominator, protocol and failure definition; a latency number needs hardware, timing boundaries and a sampling procedure. Even two studies using the same benchmark may use different task subsets, initialization or demonstration data.",
          "Use the methodology to distinguish an author's report from independently reproduced results. An editorial classification is an interpretation of a documented mechanism, not a certification of a runnable model. No performance leaderboard or independent reproduction is claimed by this reference edition."
        ],
        [
          [
            "/methodology/",
            "Check the evidence standards"
          ],
          [
            "/research/",
            "Find primary literature"
          ]
        ]
      ],
      [
        "One ecosystem, three distinct responsibilities",
        [
          "This site explains existing literature and how to interpret model evidence. The research initiative at worldactionmodel.org develops original scientific questions and methods; wam.run addresses experimental execution and qualification. Evidence and editorial publication have separate responsibilities. An article or bibliography entry does not authorize access to model weights, a real experiment or deployment."
        ],
        [
          [
            "https://worldactionmodel.org/",
            "Original research"
          ],
          [
            "https://wam.run/",
            "Execution and qualification"
          ]
        ]
      ]
    ]
  },
  "pages": [
    [
      "/what-is-a-world-action-model/",
      "What is a World Action Model?",
      "A mechanism-first introduction to WAMs, world models, VLA policies, predictive features and inference-time action selection.",
      "INTRODUCTORY GUIDE",
      "What is a World Action Model?",
      "We use World Action Model (WAM) as a working term for systems where a representation of possible future outcomes contributes explicitly to action generation or selection. It is not a universally agreed classification.",
      [
        [
          "World models: predicting possible changes",
          [
            "A world model represents how observations or states can change over time, sometimes conditioned on candidate actions. It may predict video, a compact latent state, dynamics, rewards or other quantities relevant to a task. It need not output a robot command. The World Models paper by Ha and Schmidhuber describes a learned environment model used to support a separate policy; it is an example of why prediction and action selection should not be treated as identical."
          ],
          [
            [
              "https://arxiv.org/abs/1803.10122v4",
              "Ha & Schmidhuber — World Models (2018, v4)"
            ]
          ]
        ],
        [
          "Action policies and VLA models",
          [
            "A policy maps available information to an action or a sequence of actions. A vision-language-action model uses visual and linguistic inputs to produce actions; OpenVLA is a documented example of that interface. A VLA may use predictive representations, but the input/output label alone does not establish that it explicitly predicts a future during inference.",
            "The useful distinction is not WAM versus VLA as mutually exclusive product categories. Ask what computational steps use an estimate of a future, whether a candidate action conditions that estimate, and how the output reaches the action head."
          ],
          [
            [
              "https://arxiv.org/abs/2406.09246v3",
              "Kim et al. — OpenVLA (2024, v3)"
            ]
          ]
        ],
        [
          "Three ways prediction may influence action",
          [
            "In a cascade, a future representation conditions a separate action decoder. UniPi's author explanation describes a generated video plan followed by inverse dynamics. In feature-conditioned approaches, internal predictive features can be used without rendering all future frames; the VPP paper describes a policy using predictive visual representations. Joint generation can instead model action and observation outputs together. A candidate-evaluation system uses predicted outcomes or values to choose among actions.",
            "These are illustrative mechanisms, not mutually exclusive classes, model registry records or reproduced results. A single research work can describe several inference variants. The exact action path matters more than whether an architecture is described as generative."
          ],
          [
            [
              "https://research.google/blog/unipi-learning-universal-policies-via-text-guided-video-generation/",
              "Yang & Du — UniPi, author explanation (2023)"
            ],
            [
              "https://proceedings.mlr.press/v267/hu25g.html",
              "Hu et al. — Video Prediction Policy (ICML 2025)"
            ],
            [
              "/taxonomy/",
              "Explore architecture dimensions"
            ]
          ]
        ],
        [
          "Training objectives are not inference paths",
          [
            "A prediction loss can help shape the representation learned during training even if the deployed policy does not generate future observations. Fast-WAM v2 explicitly studies the distinction between video co-training and future generation at test time. Its authors' findings concern their experimental setting, not a universal conclusion about the value of predictive planning.",
            "When reading a paper, ask separately whether predictive supervision is used, whether future-conditioned features are computed at inference, and whether explicit future samples are generated. Do not equate any of these with generalization, efficiency or causal improvement without a relevant comparison."
          ],
          [
            [
              "https://arxiv.org/abs/2603.16666v2",
              "Yuan et al. — Fast-WAM (2026, v2)"
            ]
          ]
        ],
        [
          "What should be compared?",
          [
            "Imagine a robot deciding between two ways to move an object. A predictor might estimate what each movement would produce, whereas a direct policy may estimate a useful action from the same observation. Predictive fidelity alone does not tell us which method achieves the better decision under finite time or uncertainty. Compare what information and supervision each method receives, its compute budget, success and failure accounting, and how the outcome is measured.",
            "This is a brief conceptual orientation. Longer comparative analysis and model-specific lineage will use reviewed article editions and admitted records, rather than automatically deriving claims from this guide."
          ],
          [
            [
              "/methodology/",
              "Check the evidence standards"
            ],
            [
              "/models/",
              "Understand the model registry"
            ]
          ]
        ]
      ],
      "/taxonomy/",
      "Explore the architecture taxonomy"
    ],
    [
      "/models/",
      "Model registry and evidence",
      "How the World Action Models registry will identify exact revisions, architecture, provenance, dependencies and evidence.",
      "CATALOGUE",
      "Model registry",
      "A model name is not a reproducible decision system. This registry is designed to connect an identity to a specific documented revision and its evidence. Individual records are not yet published.",
      [
        [
          "Identity and revision",
          [
            "A future record will distinguish the model family, its specific revision and the source version from which a claim is derived. A paper, checkpoint or release name alone is not enough to resolve an executable model."
          ],
          []
        ],
        [
          "Architecture and intended scope",
          [
            "The record will describe predictive representation, action coupling, inference mode, inputs and outputs. A classification is an editorial interpretation of the available architecture evidence; an author statement is attributed separately."
          ],
          [
            [
              "/taxonomy/",
              "Explore architecture dimensions"
            ]
          ]
        ],
        [
          "Artifacts and dependencies",
          [
            "Code, weights, data, configuration and runtime dependencies are distinct. A public source link is not necessarily a complete manifest, proof of byte integrity, or a right to access and reuse a file. Unknown availability and missing evidence will stay unknown."
          ],
          []
        ],
        [
          "Evidence and publication",
          [
            "Documentary inclusion, technical qualification and independently reproduced results are different milestones. Only reviewed and authorized public records will be listed. There is no model download, execution interface or ranking here."
          ],
          [
            [
              "/methodology/",
              "Check the evidence standards"
            ],
            [
              "/articles/",
              "Explore the editorial programme"
            ]
          ]
        ]
      ],
      "/methodology/",
      "How records are reviewed"
    ],
    [
      "/taxonomy/",
      "WAM architecture taxonomy",
      "Classify predictive robot policies by action coupling, future representation and training versus inference; distinguish core and enabling approaches.",
      "CLASSIFICATION",
      "World Action Model taxonomy",
      "A working, mechanism-first classification of predictive action systems. Read each dimension separately: similar names can conceal different inference paths, and no dimension is a performance ranking.",
      [
        [
          "Scope: what is being classified?",
          [
            "The unit of analysis is a documented mechanism at a specified version or variant. A core predictive action mechanism explicitly uses a representation of possible futures in action generation or selection. An enabling world model may predict dynamics or support a policy without itself selecting actions. Related approaches remain boundary candidates when the inference role is uncertain or future supervision is restricted to training.",
            "These distinctions express the editorial scope of this reference, not an industry standard. A source may use WAM more broadly. We retain the source's terminology and explain the evidence behind any editorial interpretation."
          ],
          []
        ],
        [
          "Action coupling: how does prediction reach the decision?",
          [
            "A cascade may decode an action from a predicted state or visual plan. A feature-conditioned policy uses predictive internal representations; a joint architecture models action and future observations together. A planning system may score candidate actions against possible outcomes or value estimates. These mechanisms can coexist in one method, so the exact variant and computation path must be stated.",
            "Cosmos Policy's original preprint describes latent action, future-state and value prediction and a planning option. That description illustrates why action generation and candidate evaluation must be distinguished. It is not an independent result or an admitted registry entry."
          ],
          [
            [
              "https://arxiv.org/abs/2601.16163v1",
              "Kim et al. — Cosmos Policy (2026, v1)"
            ]
          ]
        ],
        [
          "Representation: what is predicted?",
          [
            "The predicted object may be a physical state, visual frame, compact latent feature, geometric quantity or an estimate of reward or risk. Ask whether it is conditional on action, what horizon it covers and which information it carries. The representation need not use the same coordinate system as the robot's action space.",
            "High visual quality may be useful for perception but is not sufficient evidence that the representation preserves the quantities needed for a decision. A latent can support action prediction without producing viewable video."
          ],
          []
        ],
        [
          "Inference mode: where is computation spent?",
          [
            "Separate training supervision, inference-time predictive features and explicit generated samples. Record whether future-related modules run during deployment, whether candidate search occurs, and what computation is included in reported latency. Do not infer inference behavior from the training objective or the paper title.",
            "This is a distinction within the existing coupling, representation and inference dimensions, not a new registry schema. Label a case unresolved when a paper does not expose a sufficiently clear mechanism."
          ],
          []
        ],
        [
          "How to use the taxonomy",
          [
            "Start with one exact paper edition and the specified model variant. Trace observations, language or state inputs through the predictive component and decision mechanism to the action output. Note which elements are directly described by the authors and which are editorial interpretations. Then move to the comparison methodology: the same classification does not imply the same task support, resource cost or evidence."
          ],
          [
            [
              "/methodology/",
              "Check the evidence standards"
            ],
            [
              "/research/",
              "Find primary literature"
            ]
          ]
        ]
      ],
      "/research/",
      "Read the scientific literature"
    ],
    [
      "/research/",
      "Scientific literature on WAMs",
      "A starting bibliography for world models, robot policies, predictive representations and evaluation, with original source links.",
      "LITERATURE",
      "Scientific literature",
      "Use original works to understand the mechanisms before comparing results. This selected reading guide is not a systematic review, a model inventory or a list of independently verified outcomes.",
      [
        [
          "Foundations: prediction and policy",
          [
            "Start with learned environment models and robot policies. The works below illustrate different interfaces between observation, prediction and action."
          ],
          [
            [
              "https://arxiv.org/abs/1803.10122v4",
              "Ha & Schmidhuber — World Models (2018, v4)"
            ],
            [
              "https://arxiv.org/abs/2406.09246v3",
              "Kim et al. — OpenVLA (2024, v3)"
            ],
            [
              "https://research.google/blog/unipi-learning-universal-policies-via-text-guided-video-generation/",
              "Yang & Du — UniPi, author explanation (2023)"
            ]
          ]
        ],
        [
          "Predictive representations and action",
          [
            "Read the published VPP paper for predictive features and the Cosmos Policy preprint for latent predictions and planning. Read Fast-WAM v2 as a contrast concerning training and test-time computation. These are source links, not model admissions or comparative performance claims."
          ],
          [
            [
              "https://proceedings.mlr.press/v267/hu25g.html",
              "Hu et al. — Video Prediction Policy (ICML 2025)"
            ],
            [
              "https://arxiv.org/abs/2601.16163v1",
              "Kim et al. — Cosmos Policy (2026, v1)"
            ],
            [
              "https://arxiv.org/abs/2603.16666v2",
              "Yuan et al. — Fast-WAM (2026, v2)"
            ]
          ]
        ],
        [
          "Datasets, benchmarks and metrics",
          [
            "LIBERO was introduced to study transfer in lifelong robot manipulation. A benchmark title is only the starting point: record the specific suite, task split, demonstration set and evaluation procedure. Success rates, transfer measures and latency answer different questions; avoid combining them into an unsupported general ranking."
          ],
          [
            [
              "https://arxiv.org/abs/2306.03310",
              "Liu et al. — LIBERO (2023)"
            ],
            [
              "/methodology/",
              "Check the evidence standards"
            ]
          ]
        ],
        [
          "Literature updates",
          [
            "Long-form literature reviews and source-level comparative commentary will be delivered as reviewed, versioned articles. A preprint, conference publication and project page can differ; cite the edition that supports each statement rather than silently combining results."
          ],
          [
            [
              "/articles/",
              "Explore the editorial programme"
            ]
          ]
        ]
      ],
      "/articles/",
      "Explore the editorial programme"
    ],
    [
      "/articles/",
      "World Action Models articles",
      "The editorial programme for WAM definitions, comparative model reviews and reproducibility. Articles await reviewed publication.",
      "PUBLICATIONS",
      "Articles and analysis",
      "The editorial programme covers three complementary subjects. Manuscripts are not published on this page until their exact editions are authorized for delivery.",
      [
        [
          "Foundations and terminology",
          [
            "A long-form guide will build on the introductory reference, distinguishing world models, VLA, predictive policies and the role of future representations. The existing guide is the entry point."
          ],
          [
            [
              "/what-is-a-world-action-model/",
              "Read the introductory guide"
            ]
          ]
        ],
        [
          "Comparative model landscape",
          [
            "Methodological reviews will examine architectural mechanisms, training versus inference and the boundaries of comparisons across studies. They will not serve as a substitute for reviewed model records."
          ],
          [
            [
              "/taxonomy/",
              "Explore architecture dimensions"
            ],
            [
              "/research/",
              "Find primary literature"
            ]
          ]
        ],
        [
          "Lineage and reproducibility",
          [
            "A dedicated strand will examine how model releases, code, dependencies, datasets and evaluation configuration contribute to reproducibility. Interpret any claim in its original evidence context."
          ],
          [
            [
              "/methodology/",
              "Check the evidence standards"
            ]
          ]
        ],
        [
          "Editions and review",
          [
            "An authorized public article will identify its edition, author, sources, rights and review status. The intended first public editions will carry v0.1 and distinguish openness to review from independent peer review. Until approval, no article body, author credit, release date, download or review result is asserted."
          ],
          []
        ]
      ],
      "/methodology/",
      "Read editorial standards"
    ],
    [
      "/methodology/",
      "Editorial and evaluation methodology",
      "Standards for WAM evidence, architecture claims, benchmark comparability, provenance, resource reporting and reproducibility.",
      "METHODOLOGY",
      "Editorial standards and evaluation methodology",
      "We separate what a source documents, how it is classified and what has been independently tested. A reference entry must let the reader understand the limits of its evidence.",
      [
        [
          "1. Identify the source and claim",
          [
            "Prefer the original paper, official documentation or exact release record. State the paper edition, relevant section or table and date of observation. A project page may describe a different version from a conference publication. If the underlying record cannot be verified, keep the claim unresolved rather than filling gaps with secondary summaries.",
            "An author-reported mechanism or result is attributed to the source. An editorial classification is our interpretation of that source. An independently reproduced result requires a separate evaluation with traceable conditions and evidence. These are descriptive evidence distinctions, not certification or a new numerical scoring system."
          ],
          []
        ],
        [
          "2. Specify what a comparison controls",
          [
            "Before comparing two models, identify the task, embodiment, available observations, action interface, training data and demonstrations, initialization, intervention and baseline. Record the benchmark release, suite, split and success definition. LIBERO, for example, is a benchmark of lifelong robot manipulation and knowledge transfer; naming LIBERO alone does not identify a comparable experiment.",
            "If one system receives more information, additional supervision or extra inference search, attribute the measured difference to the tested system configuration. Do not present a multi-component intervention as an isolated causal effect. Where protocols differ, explain the difference rather than rank results."
          ],
          [
            [
              "https://arxiv.org/abs/2306.03310",
              "Liu et al. — LIBERO (2023)"
            ]
          ]
        ],
        [
          "3. Interpret metrics and uncertainty",
          [
            "Report a task success rate together with the denominator, failed and aborted attempts, treatment of timeouts, aggregation across tasks and uncertainty when available. Keep trial-level success, progress scores and transfer metrics distinct. For predictive models, image quality and representation fidelity are not interchangeable with task utility or control performance.",
            "For resource comparisons, record hardware, precision, inference steps, candidate count and what the timer includes. Cold initialization, model execution, selection and end-to-end control latency answer different questions. A claimed speedup without matched measurement conditions is not a general efficiency conclusion."
          ],
          []
        ],
        [
          "4. Establish provenance without inferring permission",
          [
            "An exact model revision must be tied to the actual dependency set used: code, selected weights, configuration, tokenizer or other components, dataset version and runtime. A publisher-declared digest is different from an independently established expected digest and from a byte verification of the retained file. Neither proves permission or model safety.",
            "A paper's license does not establish the terms for model weights or datasets. Source visibility does not imply access, derivation, reuse or redistribution rights. State when provenance, file coverage, license or operational availability is unknown. A document can describe a result without authorizing retrieval or execution."
          ],
          []
        ],
        [
          "5. Review, attribution and corrections",
          [
            "An affiliated model must be disclosed. Catalogue inclusion is not an endorsement or evidence of replication. An authorized publication should name its responsible author, edition, sources and review status. AI-assisted drafting or technical checks must not be presented as human peer review or independent reproduction.",
            "Corrections to an editorial explanation do not alter the underlying model revision. Preserve prior source attribution and distinguish new observations from corrected interpretations. An article open for review is not independently peer-reviewed by default. A later scientific or execution claim needs its own traceable evidence."
          ],
          [
            [
              "/articles/",
              "Explore the editorial programme"
            ],
            [
              "/models/",
              "Understand the model registry"
            ]
          ]
        ],
        [
          "6. Where the scientific work lives",
          [
            "This reference interprets published work and establishes an evidence-aware reading framework. Original hypotheses, protocols and scientific results belong to the Research initiative; experimental runtime qualification and evidence execution belong to wam.run. Link to those responsibilities rather than duplicate their methods or operational records."
          ],
          [
            [
              "https://worldactionmodel.org/",
              "Original research"
            ],
            [
              "https://wam.run/",
              "Execution and qualification"
            ]
          ]
        ]
      ],
      "/models/",
      "Understand the model registry"
    ]
  ]
};
const {page,finish}=site({key:config.key,dir:import.meta.url,nav:config.nav});
const a=(href,label,cls='')=>'<a'+(cls?' class="'+cls+'"':'')+' href="'+esc(href)+'">'+esc(label)+'</a>';
const h=config.home;
function sectionBody(paragraphs,links=[]){
 const ps=Array.isArray(paragraphs)?paragraphs:[paragraphs];
 return ps.map(p=>'<p>'+esc(p)+'</p>').join('')+(links.length?'<ul>'+links.map(([href,label])=>'<li>'+a(href,label)+'</li>').join('')+'</ul>':'');
}
function sectionMarkup(section,i){
 const [title,paragraphs,links=[]]=section;
 return '<section id="section-'+(i+1)+'"><h2>'+esc(title)+'</h2>'+sectionBody(paragraphs,links)+'</section>';
}
const diagram='<div class="diagram" aria-label="Conceptual three-step research framework"><p class="diagram-caption">Conceptual illustration</p><svg aria-hidden="true" viewBox="0 0 320 142" fill="none"><path d="M40 104 117 44 203 89 280 25" stroke="#7086a5" stroke-dasharray="4 5" stroke-width="2"/><path d="M40 104 117 44 203 89M117 44 203 25 280 25M117 44 203 124 280 80" stroke="var(--signal)" stroke-width="2" stroke-linecap="round" opacity=".8"/><circle cx="40" cy="104" r="14" fill="#17283f" stroke="var(--signal)" stroke-width="3"/><circle cx="117" cy="44" r="18" fill="#17283f" stroke="var(--signal)" stroke-width="3"/><circle cx="203" cy="89" r="15" fill="#17283f" stroke="var(--signal)" stroke-width="3"/><circle cx="203" cy="25" r="6" fill="var(--signal)"/><circle cx="203" cy="124" r="6" fill="var(--signal)"/><circle cx="280" cy="25" r="7" fill="var(--signal)"/><circle cx="280" cy="80" r="7" fill="var(--signal)"/></svg><ol>'+h.diagram.map((label,i)=>'<li>0'+(i+1)+'<strong>'+esc(label)+'</strong></li>').join('')+'</ol></div>';
const home='<section class="hero"><div class="wrap hero-grid"><div><p class="eyebrow">'+esc(h.eyebrow)+'</p><h1>'+esc(h.headline)+'</h1><p class="lead">'+esc(h.lead)+'</p><div class="actions">'+h.cta.map(([href,label],i)=>a(href,label,i?'button secondary':'button')).join('')+'</div></div>'+diagram+'</div></section><div class="status"><div class="wrap"><strong>'+esc(h.status)+'</strong><p>'+esc(h.boundary)+'</p></div></div><section class="section wrap"><h2>'+esc(h.section)+'</h2><div class="grid">'+h.cards.map(([href,title,desc],i)=>'<a class="card" href="'+esc(href)+'"><span class="index">0'+(i+1)+'</span><h3>'+esc(title)+'</h3><p>'+esc(desc)+'</p><span class="more">View page →</span></a>').join('')+'</div></section>';
const orientation='<div class="wrap article-layout"><div class="article-body">'+h.orientation.map(sectionMarkup).join('')+'</div><aside class="aside"><h2>Reference edition</h2><p>Read the guide, then inspect the mechanism and evidence.</p><p>'+a('/methodology/','Editorial standards')+'</p></aside></div>';
page('/',h.title,h.desc,home+orientation);
for(const [path,title,desc,eyebrow,heading,lead,sections,next,nextLabel] of config.pages){
 const body='<div class="content-head"><div class="wrap"><p class="eyebrow">'+esc(eyebrow)+'</p><h1>'+esc(heading)+'</h1><p class="lead">'+esc(lead)+'</p></div></div><div class="wrap article-layout"><article class="article-body">'+sections.map(sectionMarkup).join('')+'</article><aside class="aside"><h2>On this page</h2><ul>'+sections.map(([t],i)=>'<li>'+a('#section-'+(i+1),t)+'</li>').join('')+'</ul><h2>Continue exploring</h2><p>'+a(next,nextLabel)+'</p><p>'+a('/','Return to overview')+'</p><p>Edition v0.1</p></aside></div>';
 page(path,title,desc,body);
}
finish();
