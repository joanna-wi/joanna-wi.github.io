# retinol-ci

Six Claude skills for competitive intelligence on the top US retinol skincare brands: CeraVe, La Roche-Posay, Olay, RoC and The Ordinary.

| Skill | Output | Needs |
|---|---|---|
| `prices` | Prices workbook + differences workbook | Web access |
| `product-brand-profiles` | Product_Brand_Profiles.xlsx + comparison | Web access |
| `website-summary` | Brand_Websites_Summary.xlsx + comparison | Claude in Chrome |
| `marketing-activity` | Retinol_Marketing_Activity.xlsx + comparison | Web access |
| `social-media` | Social_media.xlsx + comparison | Claude in Chrome |
| `social-listening` | Sentiment_raw.xlsx + Colab analysis guide | Web access, Google Colab |

Each skill compares its new output with the previous version published in this repository (branch `Project-3`).

## Install (Claude Code)

```
/plugin marketplace add joanna-wi/joanna-wi.github.io#Project-3
/plugin install retinol-ci@joanna-wi-plugins
```

## Use

Ask for the task in plain words (e.g. "collect current retinol prices"), or call a skill by name, e.g. `/retinol-ci:prices`.
