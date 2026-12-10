# retinol-social-media (Claude skill)

Builds `Social_media.xlsx` – retinol posts by the official accounts of CeraVe, La Roche-Posay, Olay, RoC and The Ordinary, plus user-generated content (UGC), on TikTok, Instagram, YouTube, Facebook and X – for a period you choose, and compares it with the previous version published in this repository.

**Needs:** Claude with code execution, the Claude in Chrome extension, and logins to TikTok, Instagram, Facebook and X in that Chrome.

**Use:** add the skill to Claude, then ask "run the retinol social media skill". Claude asks for the period and the logins, collects the posts, and returns `Social_media.xlsx`, `Social_media_Comparison.xlsx` and a short summary of the differences.

Contents: `SKILL.md` (workflow), `references/` (brands, products, accounts, searches, screening rules, collection methods), `scripts/` (screening, workbook builder, comparison).
