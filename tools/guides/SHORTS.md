# Daily YouTube Short (DESU OK 2026-12-09: "2 ok" = post under his accounts)

Channel: PPlayerGame (YouTube Studio, signed in in DESU's Chrome; the channel also carries another game, Scratch Tycoon, leave those alone).
One Short a day, after the daily guide page. Description always links /play/ (utm_source=youtube&utm_medium=social&utm_campaign=shorts)
and Google Play; title has the toy/material + "ASMR" + "Squish Shelf" + #shorts; "not made for kids"; Public.

Upload: push the mp4 to squish-site branch tmp-upload, in Studio open .../videos/upload?d=ud, then in the page:
fetch raw.githubusercontent.com/.../tmp-upload/v.mp4 -> File -> DataTransfer -> input[type=file] + change event (works, CORS ok).
Afterwards force-push an empty commit to tmp-upload. Title box needs cmd+a (Mac) to select all.

Queue (files in /mnt/project-files/squish-promo/), take the first unposted:
- [x] 2026-11-27 squish-mix-en.mp4  https://youtube.com/shorts/6HfuKUQGyKU
- [x] 2026-12-09 squish-jelly-en.mp4 https://youtube.com/shorts/1gbe7yvd_nM
- [x] 2026-12-10 squish-egg-en.mp4 https://youtube.com/shorts/oU9ToW6pLec (ice crystal egg)
- [x] 2026-12-22 squish-egg-zh.mp4 https://youtube.com/shorts/Wd5NTbyghbY
- [x] 2026-12-18 squish-jelly-zh.mp4 https://youtube.com/shorts/vvMkA6GmHT8 (zh title, link /zh-tw/)
- [x] 2026-12-19 squish-mix-zh.mp4 https://youtube.com/shorts/xPmgyjYV1yI
When the queue is empty: record a new 15-25 s vertical clip of the day's guide toys (recipe in project memory squish-promotion:
local build served, Playwright recordVideo 432x768 -> 1080x1920, WebAudio captured), save it to squish-promo/, add it here.
If recording fails, skip the Short that day and say so.
Note 2026-12-18: another thread also posts localized Shorts (de/vi/tr) on this channel; check Studio > Content > Shorts first and don't repeat a clip just posted.
- More clips (already posted on TikTok, not on YouTube) in squish-promo/cute-videos/:
- [x] 2026-12-23 cute-videos/bear-en.mp4 https://youtube.com/shorts/GbRj9VifslU
- [x] 2026-12-24 cute-videos/capy-vi.mp4 https://youtube.com/shorts/JPj5U_cDzok (vi title)
- [x] 2026-12-25 cute-videos/bunny-pt.mp4 https://youtube.com/shorts/NHb8Mse8hxM (pt title)
- [x] 2026-12-26 cute-videos/panda-es.mp4 https://youtube.com/shorts/fzCriwvoUWM (es title)
- [x] 2026-12-27 cute-videos/chick-ja.mp4 https://youtube.com/shorts/Y9IgVdwH98o (ja title)
- [x] 2026-12-28 cute-videos/donut-ko.mp4 https://youtube.com/shorts/1idaOZLhiUM (ko title)
- [x] 2026-12-29 cute-videos/raccoon-th.mp4 https://youtube.com/shorts/jYsKtx6tGhc (th title)
- Cute queue EMPTY after 12-29: record new clips next (recipe in memory squish-promotion).
- Upload tip: never press Escape in the upload dialog (closes it, leaves a draft). Fill title/description by JS focus on '#title-textarea #textbox' / '#description-textarea #textbox' then type; Next = document.querySelector('#next-button').click(); Public = tp-yt-paper-radio-button[name=PUBLIC]; Publish = #done-button.
- Search Console: if REQUEST INDEXING says rejected right after a push, wait a few minutes (Pages CDN) and request again.
- Check the ACTIVE channel first: DESU also uses channel DESCU (UCn0ws63FgXJikbH3IBWqFkA) in the same Chrome. If Studio shows DESCU, don't switch on your own; ask DESU (he OK'd switching back via youtube.com/channel_switcher on 12-29).
- [x] 2026-12-30 new-clips/mesh-ball-en.mp4 https://youtube.com/shorts/kvqO1LeEh34 (first self-recorded clip, links the day's guide)
- Recording new clips (works 2026-12-30): build the latest web code (squish-shelf origin/main is OLD; use the newest web commit named in squish-site's latest "Web game 1.0.x" commit message) with `npm ci && npm run build:web` in a worktree, serve dist on :8765, run squish-promo/new-clips/rec.js `<toy-id> <locale> <name>` (Playwright 432x768, ?toy=<id>, taps (216,518), audio tapped via AudioNode.connect patch), then ffmpeg: -ss tStart (from <name>.json) -t ~16, scale 1080x1920 lanczos + drawtext label, mux the .webm audio. Pick a toy matching the day's guide.
- [x] 2027-01-02 new-clips/rainbow-jelly-en.mp4 https://youtube.com/shorts/QAbNGKhTCnQ (en title, self-recorded)
