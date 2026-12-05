# Daily guide page: playbook

Goal (DESU, 2026-12-05): one new high-quality page a day on a currently trending search query, so people searching it
land on the official site's /play/ or on Google Play. Quality over volume: Google demotes thin, mass-produced pages.

1. Research (WebSearch, "extended" when results are thin): what squishy / fidget / ASMR / satisfying / relaxing-game /
   cozy-game / seasonal (holiday) queries are trending right now. Prefer queries with real demand where the game is a
   genuine answer. Skip anything already in keywords.md, and brand names used as if we were that brand.
2. Check the game really has what the page will claim: toy ids in squish-shelf/public/assets/toys/, names in
   public/assets/copy/toy-desc.en.json, rules in src/game/*.ts. Never invent features, prices or numbers.
3. Write tools/guides/pages/<slug>.html (copy the shape of an existing page): unique angle, 600-1000 words,
   a direct "answer" (quotable by AI overviews), 3-5 FAQ, a table or list where it helps, {{CTA}} mid-article,
   3-4 toy images that fit, 2-4 related slugs. English unless the trend is language-specific
   (then that language, with lang set). Health topics: no medical claims.
4. python3 tools/guides/build.py, then look at the page (local http.server + Playwright screenshot), check
   no broken images and the description is <= 155 chars.
5. Add a line to keywords.md, commit to main and push (publishes). The IndexNow workflow pings Bing/Copilot/Yandex
   by itself; Google finds it via sitemap-guides.xml (submitted in Search Console 2026-12-05). If the Claude in Chrome tools are
   available, also open Search Console (property https://squish.vitacazap.com/), inspect the new URL and click
   REQUEST INDEXING (about 10 a day allowed).
6. Every ~2 weeks: refresh an older page whose facts changed (bump "updated").
