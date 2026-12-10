# Screening rules (v6, agreed 2026-12-09)

`scripts/classify.py` implements these rules; `scripts/prepare_rows.py` applies them. Use this page to read posts the scripts cannot judge (e.g. on-image text) and to explain decisions.

## UGC: a post qualifies only if all hold
1. **Author** is not one of the brands or their parent companies, and is not **@grok** (X). Other AI accounts are screened like any author.
2. **Date** inside the chosen period.
3. **Refers to this brand's own retinol product** (caption, hashtags, title/description, TikTok captions; text normalised for fancy Unicode letters, accents and "&amp;"):
   - qualifies: an exact product name from the product list; a retailer/Amazon-style or localised name (e.g. "La Roche-Posay Pure Retinol Face Serum with Vitamin B3", "Concentré anti-rides … resurfaçant"); an identifiable reference without the product name ("La Roche-Posay retinol", "LRP retinol serum", "#larocheposayretinol", a retinol ranking that scores the brand) → product "<Brand> retinol (unspecified)"; the brand named as a retinol option in a list of retinol brands → product "Not specified".
   - does not qualify (co-mention): the brand is named only for a non-retinol product (moisturiser, Cicaplast incl. "retinol sandwich", Effaclar, Anthelios, Vitamin C, Mela B3, Hyalu B5, cleanser, body wash…) while "retinol" refers to another brand or to retinol in general – for every author type, dermatologists included.
4. **Product is on the list.** Posts only about eye creams, body products, retinal products, Granactive Retinoid, Vitamin C+ / pro-retinol etc. are excluded. A post naming a listed and a non-listed product qualifies; record only the listed one.
5. **English everywhere:** caption/title, speech and text on the image/cover. Spoken language = TikTok original-audio language; YouTube original audio track (auto-caption language if none is marked). A non-English voice-over or mainly non-English image text excludes the post even with an English caption. English text with local prices/currency is English. Applies to shops and non-US accounts too.
6. **Available.** A post that no longer opens is dropped (if it was in the previous file, say so in the notes).
7. Shops, resellers and non-US accounts are kept if 1–6 hold.

## Official accounts
- All English posts of the official account in the period are counted (for posts/week and share).
- A post is a retinol post if "retinol" appears in caption, hashtags, on-screen text, TikTok captions or YouTube title/description; retinal/retinoid-only posts are not.
- Organic/Paid = "Paid" for every official post (owned brand content). Author = "Brand: <Brand> (<account>)", collabs included.
- Product = listed product(s) named, else "Not specified".

## Organic / Paid (UGC)
- **Paid**: platform paid-partnership label (TikTok: visible "Paid partnership" only), or brand-partnership disclosure (#ad, #sponsored, #partner, #<brand>partner, "paid partnership with", "in collaboration with", "sponsored by").
- **Organic**: no disclosure; negated mentions ("not sponsored", "#notsponsored", "not paid", "isn't an ad"); affiliate-only disclosures (Amazon Associate, "I earn a small commission", affiliate/TikTok Shop links); #ad on price-deal posts without brand-partnership wording.
- **Paid (gifted product)**: #gifted, PR package, "sent to me by <brand>", #giftedbyolay, #htcx.

## Author type
- Dermatologist only with a doctor/dermatology credential in name or bio (Dr, MD, DO, FAAD, board-certified dermatologist). PA-C, NP, DNP, pharmacist, nurse → Health/science professional. Esthetician → Esthetician. Shop/store/pharmacy-type accounts → Retailer/shop. Otherwise Creator. A handle that merely contains "dr" or "derm" is not a credential.

## Topic
Up to two of: giveaway/promotion, before/after results, product review, skincare routine, how-to/tips, dermatologist advice, comparison/dupe, anti-ageing/wrinkles, acne/texture/pores, irritation/sensitive skin, eye area, body care, launch/new product, favourites/haul, pregnancy/safety; otherwise "retinol mention".
