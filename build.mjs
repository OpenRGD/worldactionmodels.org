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
    "title": "World Action Models — research reference",
    "desc": "An evidence-first guide to World Action Models, predictive policies, world models and scientific comparisons.",
    "eyebrow": "02 / UNDERSTAND",
    "headline": "Understand the models behind intelligent action.",
    "lead": "A scientific reference for predictive action selection, world representations and embodied AI. Explore definitions, model families and the evidence needed to compare them.",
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
    "status": "Editorial reference · v0.1",
    "boundary": "A working research reference, not a leaderboard. Model eligibility, source rights and independent replication require separate evidence.",
    "diagram": [
      "Define",
      "Classify",
      "Compare"
    ],
    "section": "A guide to a developing field",
    "cards": [
      [
        "/what-is-a-world-action-model/",
        "What is a World Action Model?",
        "Understand the working definition and how it relates to world models and VLA policies."
      ],
      [
        "/models/",
        "Model registry",
        "Learn which evidence belongs in a model record and how status should be interpreted."
      ],
      [
        "/articles/",
        "Articles & insights",
        "Discover the planned versioned editorial reading room."
      ]
    ]
  },
  "pages": [
    [
      "/what-is-a-world-action-model/",
      "What is a World Action Model?",
      "A working definition of World Action Models and the distinction between predictive models and action policies.",
      "Guide / working definition",
      "Prediction in the action path.",
      "A World Action Model is a working research term for a system in which an explicit prediction of possible futures informs action generation or selection.",
      [
        [
          "World model",
          "A model of how an environment may evolve under actions can support planning. A simulator alone does not necessarily provide a policy that selects actions."
        ],
        [
          "Action policy",
          "A policy maps available information to actions. A direct policy can make decisions without exposing or using an explicit future-state representation at inference."
        ],
        [
          "Predictive action",
          "A system may predict future states, latent features or outcomes to inform a choice. The representation and the action coupling should be examined rather than inferred from the name of a model."
        ],
        [
          "VLA relationship",
          "Vision-language-action and predictive action approaches can overlap. Modalities, training objectives and inference paths are different classification dimensions."
        ]
      ],
      "/taxonomy/",
      "Explore the classification"
    ],
    [
      "/models/",
      "Model registry methodology",
      "How World Action Models can be catalogued with exact sources, scope, provenance and qualification status.",
      "Models / registry",
      "A catalogue built on evidence.",
      "A useful registry records model identity and documented capabilities without claiming that every referenced artifact is accessible or approved for use.",
      [
        [
          "Model records",
          "A record should identify the exact model and version, documented architecture, inputs, outputs, source references and declared status."
        ],
        [
          "Artifact distinctions",
          "Code, weights, data and documentation can have different rights and provenance. A paper or repository link alone is not a license grant."
        ],
        [
          "Public admission",
          "No individual model record is admitted to this candidate public edition. The historical seed remains outside the public build pending review; this page is not an operational registry or model acquisition service."
        ]
      ],
      "/methodology/",
      "How records are reviewed"
    ],
    [
      "/taxonomy/",
      "World Action Model taxonomy",
      "A working taxonomy of predictive action coupling, representations and inference paths.",
      "Taxonomy / proposal",
      "Classify by mechanism, not by label.",
      "Our working classification separates what a model predicts from how that prediction contributes to action.",
      [
        [
          "Action coupling",
          "A system may use predicted outcomes for planning, joint generation, feature-conditioned selection or other inference patterns. The actual documented path determines the classification."
        ],
        [
          "Representation",
          "Predictions may use structured state, latent features, visual representations or other quantities. The representation is a separate dimension from the action space."
        ],
        [
          "Scope and limits",
          "Enabling world models, direct policies and predictive policies should not be collapsed into one leaderboard. Training-only auxiliary prediction is distinct from inference-time use."
        ],
        [
          "Comparability",
          "A fair comparison requires compatible tasks, data, metrics, resource accounting and evaluation scope. Our taxonomy is a proposal, not a community standard."
        ]
      ],
      "/research/",
      "Explore literature methodology"
    ],
    [
      "/research/",
      "World Action Model literature guide",
      "How to read research on predictive action, world models and embodied AI critically.",
      "Literature / reading guide",
      "Read the method, not just the headline.",
      "Scientific reports are most useful when their claims can be traced to methods, evaluation conditions and limitations.",
      [
        [
          "Read the task",
          "Identify the environment, observation history, actions, goals and measures of success. Results on distinct tasks are not automatically comparable."
        ],
        [
          "Read the baseline",
          "Check comparator strength, training exposure, selection opportunities, resource caps and how failures enter the reported metric."
        ],
        [
          "Read the evidence",
          "Distinguish a reported result, a reproducible procedure and an independent reproduction. Missing artifact access does not prove a claim false."
        ],
        [
          "Source review",
          "Individual literature and model records will be admitted following source and rights review. No unreviewed bibliography is rendered by this candidate."
        ]
      ],
      "/articles/",
      "Browse the publication policy"
    ],
    [
      "/articles/",
      "Articles and scientific insights",
      "The versioned editorial reading room for World Action Models articles and scientific insights.",
      "Articles / v0.1",
      "A reading room for careful research.",
      "Articles should expose the reasoning and sources behind definitions, comparisons and scientific claims.",
      [
        [
          "Current edition",
          "No article is admitted to this candidate public edition. The shared editorial CMS will provide approved exact-version publications once its delivery and release gates are satisfied."
        ],
        [
          "Review labels",
          "First public editions may be marked v0.1, open for review and not independently peer-reviewed. The labels must reflect actual review status."
        ],
        [
          "Corrections and sources",
          "Each publication should preserve exact source references, disclose affiliations, state rights and distinguish substantive revision from presentation changes."
        ]
      ],
      "/methodology/",
      "Read our editorial methodology"
    ],
    [
      "/methodology/",
      "Editorial methodology",
      "The editorial methodology for classification, attribution, source rights and evaluation of World Action Models.",
      "Methodology",
      "Evidence first, with transparent attribution.",
      "The reference aims to be useful without implying independent qualification or endorsement of the models it describes.",
      [
        [
          "Source priority",
          "Prefer original papers, official documentation and exact releases for attributed technical claims. Separate source statements from editorial interpretations."
        ],
        [
          "Conflicts",
          "An affiliated model must be disclosed. The presence of a model or paper in a future catalogue is not an endorsement or proof of replication."
        ],
        [
          "Rights and access",
          "Check the actual artifact and operation-specific terms before acquisition or use. Distinguish publicly readable references from authorized redistribution."
        ],
        [
          "Versioning",
          "Separate historical reports, editorial corrections and independent observations. A changed record should identify the affected edition and preserve the prior evidence."
        ]
      ],
      "/models/",
      "Read the registry boundary"
    ]
  ]
};
const {page,finish}=site({key:config.key,dir:import.meta.url,nav:config.nav});
const a=(href,label,cls='')=>'<a'+(cls?' class="'+cls+'"':'')+' href="'+esc(href)+'">'+esc(label)+'</a>';
const h=config.home;
const diagram='<div class="diagram" aria-label="Conceptual three-step research framework"><p class="diagram-caption">Conceptual flow · not an execution trace</p><svg aria-hidden="true" viewBox="0 0 320 142" fill="none"><path d="M40 104 117 44 203 89 280 25" stroke="#7086a5" stroke-dasharray="4 5" stroke-width="2"/><path d="M40 104 117 44 203 89M117 44 203 25 280 25M117 44 203 124 280 80" stroke="var(--signal)" stroke-width="2" stroke-linecap="round" opacity=".8"/><circle cx="40" cy="104" r="14" fill="#17283f" stroke="var(--signal)" stroke-width="3"/><circle cx="117" cy="44" r="18" fill="#17283f" stroke="var(--signal)" stroke-width="3"/><circle cx="203" cy="89" r="15" fill="#17283f" stroke="var(--signal)" stroke-width="3"/><circle cx="203" cy="25" r="6" fill="var(--signal)"/><circle cx="203" cy="124" r="6" fill="var(--signal)"/><circle cx="280" cy="25" r="7" fill="var(--signal)"/><circle cx="280" cy="80" r="7" fill="var(--signal)"/></svg><ol>'+h.diagram.map((label,i)=>'<li>0'+(i+1)+'<strong>'+esc(label)+'</strong></li>').join('')+'</ol></div>';
const home='<section class="hero"><div class="wrap hero-grid"><div><p class="eyebrow">'+esc(h.eyebrow)+'</p><h1>'+esc(h.headline)+'</h1><p class="lead">'+esc(h.lead)+'</p><div class="actions">'+h.cta.map(([href,label],i)=>a(href,label,i?'button secondary':'button')).join('')+'</div></div>'+diagram+'</div></section><div class="status"><div class="wrap"><strong>'+esc(h.status)+'</strong><p>'+esc(h.boundary)+'</p></div></div><section class="section wrap"><p class="eyebrow">Explore / 01</p><h2>'+esc(h.section)+'</h2><div class="grid">'+h.cards.map(([href,title,desc],i)=>'<a class="card" href="'+esc(href)+'"><span class="index">0'+(i+1)+'</span><h3>'+esc(title)+'</h3><p>'+esc(desc)+'</p><span class="more">Read more →</span></a>').join('')+'</div></section>';
page('/',h.title,h.desc,home);
for(const [path,title,desc,eyebrow,heading,lead,sections,next,nextLabel] of config.pages){
 const body='<div class="content-head"><div class="wrap"><p class="eyebrow">'+esc(eyebrow)+'</p><h1>'+esc(heading)+'</h1><p class="lead">'+esc(lead)+'</p></div></div><div class="wrap article-layout"><article class="article-body">'+sections.map(([t,p],i)=>'<section id="section-'+(i+1)+'"><h2>'+esc(t)+'</h2><p>'+esc(p)+'</p></section>').join('')+'</article><aside class="aside"><h2>On this page</h2><ul>'+sections.map(([t],i)=>'<li>'+a('#section-'+(i+1),t)+'</li>').join('')+'</ul><h2>Continue exploring</h2><p>'+a(next,nextLabel)+'</p><p>'+a('/','Return to overview')+'</p><p>Version v0.1 · candidate information only.</p></aside></div>';
 page(path,title,desc,body);
}
finish();
