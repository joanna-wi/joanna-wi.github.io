# Collection methods (Claude in Chrome)

Work in the user's Chrome through the `mcp__claude-in-chrome__*` tools, in a tab group of your own (one tab per platform). The user is logged in. Read data from the page the platform has already loaded, or fetch public pages of the same site from inside that tab. Batch actions with `browser_batch`.

## Rules that always apply
- **Stop and ask** when you meet a login wall, CAPTCHA/puzzle, "suspicious activity", rate-limit or error page, region block, or a consent screen. Tell the user the site, the tab, and what they need to do; wait for "done". Never solve CAPTCHAs, never enter passwords, never keep fetching while a CAPTCHA is showing.
- Do not read cookies or tokens, do not call private APIs with copied app IDs or custom headers (e.g. Instagram `?__a=1` with an `X-IG-App-ID` header), do not use third-party scrapers, mirrors or caches.
- Slow down when a site starts returning errors: one page every 2–3 s; pause a minute after 3 failures in a row; after a second run of failures, stop and ask.
- Save progress after each brand × platform to `data/` (JSONL files described in `scripts/prepare_rows.py`) and update `data/PROGRESS.md`, so a session limit or a lost tab costs little.

## Moving data from the browser to the workspace
Build JSON lines in the page, then show them in a plain `<pre>` and read with `get_page_text`:
`const pre=document.createElement('pre'); pre.textContent='BEGIN\n'+lines.join('\n')+'\nEND'; document.body.replaceChildren(pre)` (use `replaceChildren`, not `innerHTML`: YouTube blocks innerHTML). `get_page_text` returns at most ~50,000 characters: send chunks of ≤ 40,000 characters and check that each chunk ends with `END`. Keep long-running fetch loops in `async` code that stores results in `localStorage` (or `sessionStorage` on Facebook, which clears localStorage) and poll it; a single JS call times out after ~45 s. After reading a chunk, reload the page (the `<pre>` replaced the app).

## Dates
- TikTok: video ID → `BigInt(id) >> 32n` = Unix seconds.
- X: `(BigInt(id) >> 22n) + 1288834974657n` = Unix ms.
- Instagram: `taken_at` (Unix seconds) in the post record.
- YouTube: `publishDate` / `uploadDate` from the watch page (ISO).
- Facebook: `creation_time` (Unix seconds) on the Story record.

## TikTok
- **Post details (official and UGC):** `fetch('/@x/video/<id>')` from a tiktok.com tab, then parse `<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__">` → `__DEFAULT_SCOPE__['webapp.video-detail'].itemInfo.itemStruct`. Fields: `desc` (caption), `createTime`, `author.uniqueId` / `author.nickname` / `author.signature` (bio), `statsV2.diggCount` (likes) / `statsV2.commentCount`, `claInfo.originalLanguageInfo.language` (spoken language of the original audio → `audio_lang`), `video.subtitleInfos` / `claInfo.captionInfos` (WebVTT captions → `transcript`, fetch the URL), `stickersOnItem[].stickerText` (on-screen text), `video.cover` or `imagePost.images[0]` (cover image for the image-text check).
- **Paid label:** `platform_paid` = `isAd && adLabelVersion == 2 && !isECVideo` (the visible "Paid partnership" label). `isAd` alone, or a TikTok Shop/affiliate video (`isECVideo`), is not paid.
- **Official accounts:** open `tiktok.com/@<handle>`; `webapp.user-detail.userInfo.statsV2` gives `followerCount` (exact) and `videoCount`. Scroll the grid to the start of the period; collect video IDs from `[data-e2e=user-post-item] a[href*="/video/"]`; decode dates from IDs. Count all English posts per year (caption + audio language) and fetch details for every retinol post.
- **UGC search:** `tiktok.com/search/video?q=<query>`; scroll and collect links in rank order; fetch details per video.

## Instagram
- **Post details:** open the post (`/p/<code>/` or `/reel/<code>/`) and read the Relay store through the React fiber of the page (`dependencies.firstContext` → `getStore().getSource()`); post records hold `code`, `taken_at`, `caption.text`, `user.username` / `full_name`, `like_count`, `comment_count`, `product_type` (clips = reel, carousel_container = carousel, feed = photo), `is_paid_partnership`, `sponsor_tags` (→ `platform_paid`). Navigate post to post with `location.assign` from a queue kept in `localStorage`, ~2.5 s apart, ≤ 20 posts per `browser_batch`.
- **Official accounts:** profile page gives exact follower count (`edge_followed_by` / `follower_count` in the store). Scroll the grid to the period start; read captions from the store; count English posts per year.
- **UGC search:** hashtag pages `instagram.com/explore/tags/<tag>/` (top + recent) return Relay records directly; keep rank order.
- **Image text:** `instagram.com/p/<code>/media/?size=m` returns the first image (load it as `<img>` from an instagram.com tab).
- Instagram throttles quickly: if a post URL shows an error page, wait, reload instagram.com and continue; if it keeps happening, record the remaining posts' old engagement and say so in `notes.json`.

## YouTube
- **Video details:** fetch the watch page `/watch?v=<id>` and parse `ytInitialPlayerResponse`: `videoDetails.title`, `shortDescription`, `author`, `lengthSeconds` (≤ 180 s and vertical = "YouTube Short"), `microformat.playerMicroformatRenderer.publishDate`, `paidContentOverlay` (→ `platform_paid`), audio tracks in `streamingData.adaptiveFormats[].audioTrack` (the track with `audioIsDefault` or a display name containing "original" → `audio_lang`), auto-caption tracks in `captions.playerCaptionsTracklistRenderer.captionTracks` (kind `asr` → `auto_caption_langs`). Likes: regex `like this video along with ([\d,]+)` on the page; comments: `commentCount` in `ytInitialData` (or the engagement panel). Put `title + ' || ' + description` in `caption`. Transcripts are not available; do not try `get_transcript`.
- **Official channels:** channel page subscriber count (as displayed, rounded); Videos and Shorts tabs back to the period start (relative dates → use the watch page publish date).
- **UGC search:** `youtube.com/results?search_query=<query>` (or `/youtubei/v1/search` from the page with the page's own client context); keep rank order.
- **Image text:** `https://i.ytimg.com/vi/<id>/hqdefault.jpg`.

## Facebook
- Read the Comet Relay store: `require('CometRelayEnvironment').getStore().getSource()`; `Story` records hold `creation_time`, `url`, `message.text` (follow `__ref`s), and `feedback` → `reactors.count` (likes = all reactions) and `comment_rendering_instance…comments.total_count`. Only ~3 stories load per scroll step: scroll slowly to the period start. Use `sessionStorage`. A "Sponsored" or "Paid partnership" label → `platform_paid`.
- Page follower count: as displayed on the page (rounded).
- **UGC:** Facebook post search (`facebook.com/search/posts?q=<query>`) returns ~40 results; collect what loads, no top-up.
- Facebook may redirect to a local-language page or show a region notice: ask the user.

## X
- The DOM has no stable test IDs; read the Relay store of x.com: `Tweet` records hold `legacy.full_text` / `note_tweet` (long posts), `created_at` (or decode the ID), `legacy.lang` (→ `text_lang`), `legacy.favorite_count`, `legacy.reply_count`, `core.user_results.result.core.screen_name` / `name`, and `content_disclosure` (→ `platform_paid`).
- Official: profile follower count as displayed; Posts tab back to the period start; exclude reposts ("RT @").
- **UGC search:** `x.com/search?q=<query>&f=live` (Latest) and the Top tab; each loads ~20–80 results. Exclude posts by @grok and the brands' own accounts.

## On-image text check (all Instagram, TikTok and YouTube posts kept)
Build contact sheets in a tab of the same site: a grid of 24–40 numbered `<img>` thumbnails (Instagram media URL, TikTok cover with `referrerPolicy='no-referrer'`, YouTube hqdefault), take a screenshot or zoom, and mark posts whose image text is mainly non-English (`image_text_non_english: true`). Also read TikTok `stickersOnItem` text. Brand logos, product names and prices do not count as non-English text.
