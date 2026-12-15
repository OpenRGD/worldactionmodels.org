import {site,esc} from './site.mjs';
const config = {
  "key": "knowledge",
  "nav": [
    [
      "/what-is-a-world-action-model/",
      "Guide"
    ],
    [
      "/models/",
      "Models"
    ],
    [
      "/taxonomy/",
      "Taxonomy"
    ],
    [
      "/research/",
      "Literature"
    ],
    [
      "/articles/",
      "Articles"
    ]
  ],
  "home": {
    "title": "World Action Models — Models and taxonomy",
    "desc": "An evidence-first guide to World Action Models, predictive policies, world models and scientific comparisons.",
    "eyebrow": "SCIENTIFIC REFERENCE",
    "headline": "World Action Models",
    "lead": "A reference for predictive action models: how they represent the future, how predictions influence actions, and how they relate to world models and vision-language-action policies.",
    "cta": [
      [
        "/what-is-a-world-action-model/",
        "What is a WAM?"
      ],
      [
        "/taxonomy/",
        "Taxonomy"
      ]
    ],
    "status": "Editorial edition · v0.1",
    "boundary": "A working taxonomy and reference guide. Individual model records and articles are in preparation.",
    "diagram": [
      "Define",
      "Classify",
      "Compare"
    ],
    "section": "Reference",
    "cards": [
      [
        "/what-is-a-world-action-model/",
        "What is a World Action Model?",
        "Definitions, world models and VLA policies."
      ],
      [
        "/taxonomy/",
        "Taxonomy",
        "Classify models by representation and action coupling."
      ],
      [
        "/methodology/",
        "Editorial standards",
        "Sources, attribution and model comparisons."
      ]
    ]
  },
  "pages": [
    [
      "/what-is-a-world-action-model/",
      "What is a World Action Model?",
      "We use World Action Model as a working term for systems in which a prediction of possible futures contributes explicitly to action generation or selection.",
      "DEFINITION",
      "What is a World Action Model?",
      "We use World Action Model as a working term for systems in which a prediction of possible futures contributes explicitly to action generation or selection.",
      [
        [
          "World models",
          "A world model predicts how an environment may evolve, often conditioned on an action. A simulator can provide those predictions without selecting the actions itself."
        ],
        [
          "Action policies",
          "A policy maps available information to an action or action sequence. A direct policy may learn effective decisions without using an explicit future-state representation during inference."
        ],
        [
          "Predictive action models",
          "The defining question is how predicted states, visual latents or outcomes influence the action path. A model that predicts video is not necessarily a predictive action policy."
        ],
        [
          "Relationship to VLA",
          "Vision-language-action (VLA) describes a family of models that use visual and language inputs to produce actions. Predictive action and VLA are not mutually exclusive: their overlap depends on the inference architecture."
        ]
      ],
      "/taxonomy/",
      "Taxonomy"
    ],
    [
      "/models/",
      "Model registry",
      "The registry will distinguish predictive action models, enabling world models and related approaches.",
      "CATALOGUE",
      "Model registry",
      "The registry will distinguish predictive action models, enabling world models and related approaches.",
      [
        [
          "Availability",
          "Individual model records are not yet published."
        ],
        [
          "Record structure",
          "Each record will identify the model version, documented architecture, inputs, outputs, sources and artifact status."
        ],
        [
          "Artifacts",
          "Code, model weights and datasets can have different license terms and availability."
        ]
      ],
      "/methodology/",
      "How records are reviewed"
    ],
    [
      "/taxonomy/",
      "World Action Model taxonomy",
      "The working taxonomy describes predictive systems along independent dimensions rather than ranking them by a single model label.",
      "CLASSIFICATION",
      "World Action Model taxonomy",
      "The working taxonomy describes predictive systems along independent dimensions rather than ranking them by a single model label.",
      [
        [
          "Action coupling",
          "A model can generate predictions and actions jointly, condition an action decoder on predicted features or evaluate several candidate actions through a world model. The classification depends on the documented inference mechanism."
        ],
        [
          "Predictive representation",
          "A prediction may concern structured physical state, images, latent features, geometry or expected outcomes. The representation and the action space need not have the same form."
        ],
        [
          "Training versus inference",
          "A policy trained with an auxiliary prediction objective is not necessarily using predictions explicitly at inference. Separate training objectives from the deployed computation path."
        ],
        [
          "Comparison",
          "Compare systems only in a specified task and evaluation setting. Training data, hardware, sampling strategy and failure accounting can affect apparent performance. This taxonomy is a working proposal, not an industry standard."
        ]
      ],
      "/research/",
      "Scientific literature"
    ],
    [
      "/research/",
      "Scientific literature",
      "A bibliography of primary research on predictive action, world models and embodied AI is in preparation.",
      "LITERATURE",
      "Scientific literature",
      "A bibliography of primary research on predictive action, world models and embodied AI is in preparation.",
      [
        [
          "Scope",
          "The catalogue will distinguish research papers, technical reports and original implementation documentation."
        ],
        [
          "Evaluation",
          "When describing a result, identify its task, baseline, metrics and the evidence available for reproduction."
        ]
      ],
      "/articles/",
      "Articles"
    ],
    [
      "/articles/",
      "Articles and analysis",
      "Long-form articles will examine model architectures, terminology and scientific comparisons.",
      "PUBLICATIONS",
      "Articles and analysis",
      "Long-form articles will examine model architectures, terminology and scientific comparisons.",
      [
        [
          "Availability",
          "The first articles are in preparation."
        ],
        [
          "Editions",
          "Publications will identify their version, author, sources, rights and review status."
        ]
      ],
      "/methodology/",
      "Editorial standards"
    ],
    [
      "/methodology/",
      "Editorial standards",
      "The reference uses primary sources where available and distinguishes documented facts from editorial interpretation.",
      "METHODOLOGY",
      "Editorial standards",
      "The reference uses primary sources where available and distinguishes documented facts from editorial interpretation.",
      [
        [
          "Sources",
          "Prefer original papers, official documentation and exact release references. Record the scope and date of a technical observation."
        ],
        [
          "Affiliation",
          "An affiliated model must be disclosed. Catalogue inclusion is not an endorsement or evidence of replication."
        ],
        [
          "Licenses",
          "A paper's license does not establish the terms for model weights or datasets. Artifact availability and permitted operations must be checked separately."
        ],
        [
          "Revisions",
          "Separate corrections to an editorial record from changes in the underlying model or evidence. Preserve the meaning and attribution of historical observations."
        ]
      ],
      "/models/",
      "Model registry"
    ]
  ]
};
const {page,finish}=site({key:config.key,dir:import.meta.url,nav:config.nav});
const a=(href,label,cls='')=>'<a'+(cls?' class="'+cls+'"':'')+' href="'+esc(href)+'">'+esc(label)+'</a>';
const h=config.home;
const diagram='<div class="diagram" aria-label="Conceptual three-step research framework"><p class="diagram-caption">Conceptual illustration</p><svg aria-hidden="true" viewBox="0 0 320 142" fill="none"><path d="M40 104 117 44 203 89 280 25" stroke="#7086a5" stroke-dasharray="4 5" stroke-width="2"/><path d="M40 104 117 44 203 89M117 44 203 25 280 25M117 44 203 124 280 80" stroke="var(--signal)" stroke-width="2" stroke-linecap="round" opacity=".8"/><circle cx="40" cy="104" r="14" fill="#17283f" stroke="var(--signal)" stroke-width="3"/><circle cx="117" cy="44" r="18" fill="#17283f" stroke="var(--signal)" stroke-width="3"/><circle cx="203" cy="89" r="15" fill="#17283f" stroke="var(--signal)" stroke-width="3"/><circle cx="203" cy="25" r="6" fill="var(--signal)"/><circle cx="203" cy="124" r="6" fill="var(--signal)"/><circle cx="280" cy="25" r="7" fill="var(--signal)"/><circle cx="280" cy="80" r="7" fill="var(--signal)"/></svg><ol>'+h.diagram.map((label,i)=>'<li>0'+(i+1)+'<strong>'+esc(label)+'</strong></li>').join('')+'</ol></div>';
const home='<section class="hero"><div class="wrap hero-grid"><div><p class="eyebrow">'+esc(h.eyebrow)+'</p><h1>'+esc(h.headline)+'</h1><p class="lead">'+esc(h.lead)+'</p><div class="actions">'+h.cta.map(([href,label],i)=>a(href,label,i?'button secondary':'button')).join('')+'</div></div>'+diagram+'</div></section><div class="status"><div class="wrap"><strong>'+esc(h.status)+'</strong><p>'+esc(h.boundary)+'</p></div></div><section class="section wrap"><h2>'+esc(h.section)+'</h2><div class="grid">'+h.cards.map(([href,title,desc],i)=>'<a class="card" href="'+esc(href)+'"><span class="index">0'+(i+1)+'</span><h3>'+esc(title)+'</h3><p>'+esc(desc)+'</p><span class="more">View page →</span></a>').join('')+'</div></section>';
page('/',h.title,h.desc,home);
for(const [path,title,desc,eyebrow,heading,lead,sections,next,nextLabel] of config.pages){
 const body='<div class="content-head"><div class="wrap"><p class="eyebrow">'+esc(eyebrow)+'</p><h1>'+esc(heading)+'</h1><p class="lead">'+esc(lead)+'</p></div></div><div class="wrap article-layout"><article class="article-body">'+sections.map(([t,p],i)=>'<section id="section-'+(i+1)+'"><h2>'+esc(t)+'</h2><p>'+esc(p)+'</p></section>').join('')+'</article><aside class="aside"><h2>On this page</h2><ul>'+sections.map(([t],i)=>'<li>'+a('#section-'+(i+1),t)+'</li>').join('')+'</ul><h2>Continue exploring</h2><p>'+a(next,nextLabel)+'</p><p>'+a('/','Return to overview')+'</p><p>Edition v0.1</p></aside></div>';
 page(path,title,desc,body);
}
finish();
