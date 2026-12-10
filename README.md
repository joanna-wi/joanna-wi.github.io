# Project 3 – Retinol competitive intelligence

Competitive intelligence on five top-selling US retinol skincare brands: CeraVe, La Roche-Posay, Olay, RoC and The Ordinary. Analysis period: 1 January 2025 onward. Market: United States.

## Branch structure

```
Project-3/
├── .claude-plugin/
│   └── marketplace.json            Plugin marketplace entry (lists retinol-ci)
├── plugins/
│   └── retinol-ci/                 Claude plugin with the six collection skills
│       ├── .claude-plugin/plugin.json
│       ├── README.md
│       └── skills/
│           ├── prices/
│           ├── product-brand-profiles/
│           ├── website-summary/
│           ├── marketing-activity/   (incl. scripts/)
│           ├── social-media/         (incl. references/, scripts/)
│           └── social-listening/
├── Products/
│   └── products.md                 Products in scope (brand, product, parent company)
├── Brand and product profiles/
│   └── Product_Brand_Profiles.xlsx Product and brand profiles
├── Distribution/
│   └── Prices.xlsx                 US retailer prices, availability, promotions
├── Website/
│   └── Brand_Websites_Summary.xlsx Comparison of official US brand websites
├── Promotion/
│   ├── Retinol_Marketing_Activity.xlsx  Campaigns, influencers, collaborations, HCP, earned media
│   └── Social_media.xlsx           Retinol content on brand accounts and UGC
└── Social listening/
    ├── Sentiment_raw.xlsx          Raw consumer reviews and social comments
    ├── retinol_sentiment_analysis_updated.ipynb   Sentiment analysis (Google Colab)
    ├── retinol_sentiment_analysis_updated.py      Same analysis as a script
    └── Analysis results/           Output CSVs: sentiment, concepts, themes, top terms
                                    (by brand, product, platform and source)
```

## Data files and the skills that build them

| Data file | Skill |
|---|---|
| `Distribution/Prices.xlsx` | `prices` |
| `Brand and product profiles/Product_Brand_Profiles.xlsx` | `product-brand-profiles` |
| `Website/Brand_Websites_Summary.xlsx` | `website-summary` |
| `Promotion/Retinol_Marketing_Activity.xlsx` | `marketing-activity` |
| `Promotion/Social_media.xlsx` | `social-media` |
| `Social listening/Sentiment_raw.xlsx` | `social-listening` |

Each skill builds a new version of its file and compares it with the version on this branch. Replace the file here after each run so the next comparison uses the latest data.

## Using the plugin (Claude Code)

```
/plugin marketplace add joanna-wi/joanna-wi.github.io#Project-3
/plugin install retinol-ci@joanna-wi-plugins
```

Call a skill by name, e.g. `/retinol-ci:prices`, or describe the task. `website-summary` and `social-media` require Claude in Chrome.
