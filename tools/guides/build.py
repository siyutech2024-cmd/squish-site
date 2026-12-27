#!/usr/bin/env python3
"""Builds the /guides/ articles of squish.vitacazap.com.

Each article is one file in tools/guides/pages/<slug>.html:
  <!--meta { JSON } -->   then the article body as an HTML fragment (h2, p, ul, table...).
Meta keys: title (<title>, <=60 chars), h1, description (<=155 chars), answer (the quick answer shown first,
1-3 plain sentences that an AI overview can quote), keywords (list, the queries this page targets),
published / updated (YYYY-MM-DD), toys (list of toy ids, first one is the hero image),
faq (list of [question, answer]), related (list of slugs), lang (default en).

Run:  python3 tools/guides/build.py [--toys ../squish-shelf/public/assets/toys]
Writes guides/<slug>/index.html, guides/index.html, guides/img/*.webp, sitemap-guides.xml
and makes sure robots.txt names sitemap-guides.xml. Never deletes files.
Then submit new/changed URLs:  python3 tools/guides/indexnow.py <url> [<url> ...]"""
import html, json, os, re, sys

SITE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(SITE, 'tools', 'guides', 'pages')
OUT = os.path.join(SITE, 'guides')
BASE = 'https://squish.vitacazap.com'
PLAY = 'https://play.google.com/store/apps/details?id=com.descu.squishshelf'
TOYS = os.path.join(os.path.dirname(SITE), 'squish-shelf', 'public', 'assets', 'toys')
if '--toys' in sys.argv: TOYS = sys.argv[sys.argv.index('--toys') + 1]

def esc(s): return html.escape(s, quote=True)

# page chrome per language (articles with meta.lang other than en use these; ar is written right to left)
UI = {
    'en': {'guides': 'Guides', 'by': 'By the Squish Shelf team · Published {d}', 'upd': ' · Updated {d}', 'cap': '{n}: toys you can squeeze in Squish Shelf',
           'alt': '{n} squishy toy in Squish Shelf', 'web': 'Play free in your browser', 'play': 'Get it on Google Play',
           'cta': 'Try it now: free, no ads, no download in the browser.', 'faq': 'Questions people ask', 'more': 'More squishy guides',
           'home': 'Squish Shelf home', 'all': 'All guides', 'playlink': 'Play', 'privacy': 'Privacy', 'hub': '/guides/'},
    'ar': {'guides': 'الأدلة', 'by': 'بقلم فريق Squish Shelf · نُشر في {d}', 'upd': ' · حُدّث في {d}', 'cap': '{n}: ألعاب يمكنك عصرها في Squish Shelf',
           'alt': 'لعبة سكويشي {n} في Squish Shelf', 'web': 'العب مجانًا في المتصفح', 'play': 'حمّلها من Google Play',
           'cta': 'جرّبها الآن: مجانية، بدون إعلانات، وبدون تحميل في المتصفح.', 'faq': 'أسئلة شائعة', 'more': 'أدلة سكويشي أخرى',
           'home': 'الصفحة الرئيسية', 'all': 'كل الأدلة', 'playlink': 'العب', 'privacy': 'الخصوصية', 'hub': '/ar/guides/'},
}
RTL = {'ar'}

def load():
    pages = []
    for fn in sorted(os.listdir(SRC)):
        if not fn.endswith('.html'): continue
        raw = open(os.path.join(SRC, fn), encoding='utf-8').read()
        m = re.match(r'\s*<!--meta\s*(\{.*?\})\s*-->\s*(.*)\Z', raw, re.S)
        if not m: sys.exit(f'{fn}: missing <!--meta {{...}} --> header')
        meta = json.loads(m.group(1)); meta['slug'] = fn[:-5]; meta['body'] = m.group(2).strip()
        for k in ('title', 'h1', 'description', 'answer', 'published', 'toys', 'faq'):
            if not meta.get(k): sys.exit(f'{fn}: meta.{k} is required')
        meta.setdefault('updated', meta['published']); meta.setdefault('related', []); meta.setdefault('lang', 'en')
        if len(meta['description']) > 160: print(f'warning {fn}: description is {len(meta["description"])} chars')
        pages.append(meta)
    return sorted(pages, key=lambda p: (p['published'], p['slug']), reverse=True)

def image(toy):
    """Copies the toy's art into guides/img/ (480px webp) once; returns its site path."""
    dst = os.path.join(OUT, 'img', toy + '.webp')
    if not os.path.exists(dst):
        src = os.path.join(TOYS, toy, 'hero.webp')
        if not os.path.exists(src): sys.exit(f'no art for toy {toy} at {src}')
        from PIL import Image
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        im = Image.open(src).convert('RGBA'); im.thumbnail((480, 480)); im.save(dst, 'WEBP', quality=82, method=6)
    return f'/guides/img/{toy}.webp'

_NAMES = None
def toy_name(toy):
    """The toy's English name as the game shows it (read from the game's toy descriptions), else from its id."""
    global _NAMES
    if _NAMES is None:
        _NAMES = {}
        f = os.path.join(os.path.dirname(TOYS), 'copy', 'toy-desc.en.json')
        if os.path.exists(f):
            for k, v in json.load(open(f, encoding='utf-8')).items():
                m = re.search(r'(?:on|Snap|Crush|Press|Slice|peel|Squish and stretch|Poke|Squeeze|Pull|Knead|with) (.+?)(?: along| into| to| and| gently| for|\.)', v)
                if m: _NAMES[k.split('.')[1]] = m.group(1)
    if toy == 'color-color-change-capybara' and toy not in _NAMES:
        return 'Color-Change Capybara'
    return _NAMES.get(toy) or ' '.join(w.capitalize() for w in toy.split('-')[1:])

CSS = """:root{--ink:#3B2E2A;--muted:#7A6670;--pink:#E2557A;--card:#fff}
*{box-sizing:border-box}body{margin:0;background:linear-gradient(#FFE3EC,#FFF6EC 420px);color:var(--ink);font:17px/1.7 Nunito,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"PingFang SC","Noto Sans","Noto Sans Arabic",Tahoma,sans-serif}
main{max-width:760px;margin:0 auto;padding:24px 16px 64px}a{color:var(--pink)}
.crumbs{font-size:14px;color:var(--muted);margin:0 0 10px}.crumbs a{color:var(--muted)}
h1{font-size:clamp(28px,6vw,38px);line-height:1.2;margin:6px 0 10px}.meta{color:var(--muted);font-size:14px;margin:0 0 16px}
.answer{background:#fff;border-left:6px solid var(--pink);border-radius:16px;padding:14px 18px;margin:0 0 18px;font-size:18px}[dir=rtl] .answer{border-left:0;border-right:6px solid var(--pink)}
.hero{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin:8px 0 6px}.hero img{width:150px;height:150px;object-fit:contain;background:#fff;border-radius:22px;box-shadow:0 6px 18px rgba(226,85,122,.10)}
.hero figcaption{width:100%;text-align:center;color:var(--muted);font-size:14px}
article,section{background:var(--card);border-radius:22px;padding:20px 22px;margin:18px 0;box-shadow:0 4px 16px rgba(226,85,122,.06)}
h2{font-size:22px;line-height:1.3;margin:22px 0 6px}article h2:first-child{margin-top:0}h3{font-size:18px;margin:16px 0 4px}
table{border-collapse:collapse;width:100%;font-size:15px}th,td{border-bottom:1px solid #F3E3D2;padding:8px 6px;text-align:left;vertical-align:top}[dir=rtl] th,[dir=rtl] td{text-align:right}
.cta{text-align:center;background:#fff;border-radius:22px;padding:20px;margin:18px 0}.cta p{margin:0 0 12px;font-weight:700}
.cta a{display:inline-block;margin:4px;padding:12px 20px;border-radius:999px;background:var(--pink);color:#fff;font-weight:800;text-decoration:none}.cta a.alt{background:#fff;color:var(--pink);border:2px solid #F6C3D2}
details{border-top:1px solid #F3E3D2;padding:10px 0}summary{font-weight:800;cursor:pointer}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:12px;list-style:none;padding:0;margin:0}
.cards li{background:#fff;border-radius:18px;padding:12px;box-shadow:0 4px 14px rgba(226,85,122,.07)}.cards img{width:72px;height:72px;object-fit:contain;float:right;margin-left:6px}[dir=rtl] .cards img{float:left;margin:0 6px 0 0}
.cards a{font-weight:800;text-decoration:none}.cards p{margin:4px 0 0;font-size:14px;color:var(--muted)}
footer{text-align:center;color:var(--muted);font-size:14px;margin-top:24px}"""

ANDROID_PLAY_FIRST = '''<script>// on an Android phone Google Play is the first, main button, as on the home page
document.addEventListener('DOMContentLoaded',function(){if(!/Android/i.test(navigator.userAgent))return;document.querySelectorAll('.cta').forEach(function(c){var p=c.querySelector('a[data-cta="play"]'),w=c.querySelector('a[data-cta="web"]');if(!p||!w)return;p.classList.remove('alt');w.classList.add('alt');c.insertBefore(p,c.querySelector('a[data-cta]'));if(p.href.indexOf('referrer=')<0)p.href+='&referrer='+encodeURIComponent('utm_source=site&utm_medium=guide&utm_campaign='+(location.pathname.split('/')[2]||'guides'))})});</script>'''


def gtag(slug):
    return ("<script async src=\"https://www.googletagmanager.com/gtag/js?id=G-CWFWC1WCBX\"></script><script>window.dataLayer=window.dataLayer||[];"
            "function gtag(){dataLayer.push(arguments)}gtag('js',new Date());gtag('config','G-CWFWC1WCBX',{channel:'site',allow_google_signals:false,allow_ad_personalization_signals:false});"
            "document.addEventListener('click',function(e){var a=e.target.closest('a[data-cta]');if(a)gtag('event','cta_click',{channel:'site',store:a.dataset.cta,guide:'" + slug + "'})});</script>"
            + ANDROID_PLAY_FIRST)

def cta(text, lang='en'):
    u = UI.get(lang, UI['en'])
    return (f'<div class="cta"><p>{esc(text)}</p><a data-cta="web" href="/play/">{u["web"]}</a>'
            f'<a class="alt" data-cta="play" href="{PLAY}" rel="noopener">{u["play"]}</a></div>')

def head(title, desc, url, img, ld, slug, ogtype='article', lang='en', alternates=''):
    return f'''<!doctype html>
<html lang="{lang}"{' dir="rtl"' if lang in RTL else ''}><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">{alternates}
<meta property="og:type" content="{ogtype}"><meta property="og:site_name" content="Squish Shelf"><meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}{img}">
<meta name="twitter:card" content="summary"><meta name="theme-color" content="#FFE3EC"><meta name="robots" content="max-image-preview:large">
<link rel="icon" href="/store/icon-512.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}</style>{gtag(slug)}</head>'''

def local_cta(p):
    from urllib.parse import urlencode
    u = p['labels']
    campaign = 'guide_' + p['slug'].replace('-', '_')
    tags = urlencode(dict(utm_source='squish_site', utm_medium='guide', utm_campaign=campaign))
    play = PLAY + '&' + urlencode({'referrer': tags})
    return (f'<div class="cta"><p>{esc(u["cta"])}</p>'
            f'<a data-cta="play" href="{esc(play)}" rel="noopener">{esc(u["play"])}</a>'
            f'<a class="alt" data-cta="web" href="/play/">{esc(u["web"])}</a></div>')


def local_links(pages):
    items = []
    for p in sorted(pages, key=lambda p: p['lang']):
        u = p['labels']
        items.append(f'<li lang="{p["lang"]}"><a href="/guides/{p["slug"]}/" hreflang="{p["lang"]}">'
                     f'{esc(u["language"])}</a><p>{esc(u["topic"])}</p></li>')
    return '<h2>Guides in more languages</h2><ul class="cards">' + ''.join(items) + '</ul>'


def link_landing(p):
    # Preserve the landing page's own copy and buttons. Only update its guide link.
    u = p['labels']
    path = os.path.join(SITE, u['landing'].strip('/'), 'index.html')
    with open(path, encoding='utf-8') as f:
        old = f.read()
    anchor = f'<a href="../guides/{p["slug"]}/">{esc(u["topic"])}</a>'
    new = re.sub(r'<a href="\.\./guides/(?:[a-z0-9-]+/)?">[^<]*</a>', lambda _: anchor, old, count=1)
    if new != old:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(new)


def article(p, by_slug):
    L = p['lang']
    u = p.get('labels') or UI.get(L, UI['en'])
    url = f'{BASE}/guides/{p["slug"]}/'
    imgs = [image(t) for t in p['toys']]
    ld = [{'@context': 'https://schema.org', '@type': 'Article', 'headline': p['h1'], 'description': p['description'], 'inLanguage': p['lang'],
           'datePublished': p['published'], 'dateModified': p['updated'], 'mainEntityOfPage': url, 'image': [BASE + i for i in imgs],
           'author': {'@type': 'Organization', 'name': 'Squish Shelf team', 'url': BASE + '/'},
           'publisher': {'@type': 'Organization', 'name': 'DESCU AI', 'logo': {'@type': 'ImageObject', 'url': BASE + '/store/icon-512.png'}},
           'about': p.get('keywords', [])[:5],
           'mentions': {'@type': 'VideoGame', 'name': 'Squish Shelf', 'url': BASE + '/', 'sameAs': [PLAY], 'gamePlatform': ['Android', 'Web browser'],
                        'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}}},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'Squish Shelf', 'item': BASE + '/'},
              {'@type': 'ListItem', 'position': 2, 'name': u['guides'], 'item': BASE + u['hub']},
              {'@type': 'ListItem', 'position': 3, 'name': p['h1'], 'item': url}]},
          {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in p['faq']]}]
    if 'labels' in p:
        names = ' · '.join(esc(name) for name in p['toyLabels'])
        hero = ''.join(f'<img src="{src}" alt="{esc(name)}" width="150" height="150">'
                       for src, name in zip(imgs, p['toyLabels']))
        caption = names
    else:
        hero = ''.join(f'<img src="{i}" alt="{esc(u['alt'].format(n=toy_name(t)))}" width="150" height="150"{"" if n == 0 else " loading=\"lazy\""}>' for n, (t, i) in enumerate(zip(p['toys'], imgs)))
        names = ', '.join(toy_name(t) for t in p['toys'])
        caption = esc(u['cap'].format(n=names))
    faq = f'<section><h2>{u["faq"]}</h2>' + ''.join(f'<details open><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in p['faq']) + '</section>'
    rel = [by_slug[s] for s in p['related'] if s in by_slug and s != p['slug'] and by_slug[s]['lang'] == L]
    rel += [q for q in by_slug.values() if q not in rel and q['slug'] != p['slug'] and q['lang'] == L][:max(0, 3 - len(rel))]
    related = f'<section><h2>{u["more"]}</h2>' + cards(rel[:4]) + '</section>'
    upd = u['upd'].format(d=p['updated']) if p['updated'] != p['published'] else ''
    ctext = p.get('cta', u['cta'])
    home = u.get('landing', '/ar/' if L == 'ar' else '/')
    if not rel:
        related = ''
    if 'labels' in p:
        ld[0]['mentions']['url'] = BASE + home
        ld[0]['about'] = u['topic']
        ld[1]['itemListElement'][0]['item'] = BASE + home
    buttons = local_cta(p) if 'labels' in p else cta(ctext, L)
    header = head(p['title'], p['description'], url, imgs[0], ld, p['slug'], lang=L)
    if 'labels' in p:
        header = header.replace('</style>', '''
.hero{flex-wrap:wrap;gap:2%}.hero img{width:31%;max-width:150px;height:auto;aspect-ratio:1}.hero figcaption{margin-top:8px}
.cta a{background:#b52b59}.crumbs a,footer a{color:#933655}h1,h2,h3{overflow-wrap:anywhere}
html:lang(ko) h1,html:lang(ko) h2{word-break:keep-all}
</style>''')
    return header + f'''
<body><main>
<nav class="crumbs"><a href="{home}">Squish Shelf</a> › <a href="{u['hub']}">{u['guides']}</a></nav>
<h1>{esc(p["h1"])}</h1>
<p class="meta">{u['by'].format(d=p["published"])}{upd}</p>
<p class="answer">{esc(p["answer"])}</p>
<figure class="hero">{hero}<figcaption>{caption}</figcaption></figure>
<article>
{p["body"].replace("{{CTA}}", "</article>" + cta(ctext, L) + "<article>")}
</article>
{buttons}
{faq}
{related}
<footer><a href="{home}">{u['home']}</a> · <a href="{u['hub']}">{u['all']}</a> · <a href="/play/">{u['playlink']}</a> · <a href="/privacy/">{u['privacy']}</a> · © DESCU AI</footer>
</main></body></html>
'''

def cards(pages):
    return '<ul class="cards">' + ''.join(
        f'<li><img src="{image(q["toys"][0])}" alt="" width="72" height="72" loading="lazy"><a href="/guides/{q["slug"]}/">{esc(q["h1"])}</a><p>{esc(q["description"])}</p></li>' for q in pages) + '</ul>'

def hub_ar(pages):
    url = f'{BASE}/ar/guides/'
    title = 'أدلة السكويشي وألعاب الاسترخاء | Squish Shelf'
    desc = 'أدلة عن ألعاب السكويشي وألعاب ASMR المريحة وألعاب ضد التوتر التي يمكنك لعبها مجانًا في المتصفح أو على أندرويد.'
    ld = [{'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'أدلة السكويشي', 'url': url, 'description': desc, 'inLanguage': 'ar',
           'mainEntity': {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': n + 1, 'url': f'{BASE}/guides/{p["slug"]}/', 'name': p['h1']} for n, p in enumerate(pages)]}}]
    return head(title, desc, url, image(pages[0]['toys'][0]), ld, 'hub-ar', ogtype='website', lang='ar') + f'''
<body><main>
<nav class="crumbs"><a href="/ar/">Squish Shelf</a> › الأدلة</nav>
<h1>أدلة السكويشي</h1>
<p class="answer">كل ما يخص ألعاب السكويشي والألعاب المريحة: أشهر أنواع السكويشي، وكيف يكون ملمسها، وأين يمكنك عصرها مجانًا على الإنترنت. نضيف أدلة جديدة باستمرار.</p>
{cards(pages)}
{cta("تريد أن تعصر بدل أن تقرأ؟ Squish Shelf مجانية وبدون إعلانات.", 'ar')}
<footer><a href="/ar/">الصفحة الرئيسية</a> · <a href="/play/">العب</a> · <a href="/privacy/">الخصوصية</a> · <a href="/guides/" hreflang="en">English guides</a> · © DESCU AI</footer>
</main></body></html>
'''

def hub(pages, local):
    url = f'{BASE}/guides/'
    title = 'Squishy Toy Guides & Relaxing Games | Squish Shelf'
    desc = 'Guides to squishy toys, satisfying ASMR games and stress relief you can play free in your browser or on Android.'
    ld = [{'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'Squishy guides', 'url': url, 'description': desc,
           'mainEntity': {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': n + 1, 'url': f'{BASE}/guides/{p["slug"]}/', 'name': p['h1']} for n, p in enumerate(pages)]}}]
    return head(title, desc, url, image(pages[0]['toys'][0]), ld, 'hub', ogtype='website') + f'''
<body><main>
<nav class="crumbs"><a href="/">Squish Shelf</a> › Guides</nav>
<h1>Squishy guides</h1>
<p class="answer">Everything about squishy toys and satisfying, relaxing games: what the trending squishies are, how they feel, and where you can squeeze them for free online. New guides are added often.</p>
{local_links(local)}
<h2>English guides</h2>
{cards(pages)}
{cta("Want to squeeze instead of read? Squish Shelf is free, with no ads.")}
<footer><a href="/">Squish Shelf home</a> · <a href="/play/">Play</a> · <a href="/privacy/">Privacy</a> · <a href="/ar/guides/" hreflang="ar">أدلة بالعربية</a> · © DESCU AI</footer>
</main></body></html>
'''

PRESS_UPDATED = '2026-12-09'  # bump when press/index.html changes

def main():
    pages = load(); by_slug = {p['slug']: p for p in pages}
    for p in pages:
        d = os.path.join(OUT, p['slug']); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(article(p, by_slug))
    en = [p for p in pages if p['lang'] == 'en']; ar = [p for p in pages if p['lang'] == 'ar']
    local = [p for p in pages if 'labels' in p]
    for p in local:
        link_landing(p)
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(hub(en, local))
    urls = [(f'{BASE}/guides/', max(p['updated'] for p in en + local))]
    if ar:
        d = os.path.join(SITE, 'ar', 'guides'); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(hub_ar(ar))
        urls.append((f'{BASE}/ar/guides/', max(p['updated'] for p in ar)))
    urls += [(f'{BASE}/guides/{p["slug"]}/', p['updated']) for p in pages]
    if os.path.exists(os.path.join(SITE, 'press', 'index.html')): urls.append((f'{BASE}/press/', PRESS_UPDATED))
    open(os.path.join(SITE, 'sitemap-guides.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + ''.join(f'  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n' for u, d in urls) + '</urlset>\n')
    # GEO: list every guide with its quick answer in llms.txt, so AI assistants can find and quote them.
    # build-site.py (landing pages) rewrites llms.txt; this section is re-added on every guides build.
    lf = os.path.join(SITE, 'llms.txt'); L = open(lf, encoding='utf-8').read()
    L = re.sub(r'\n## Guides \(answers\).*\Z', '', L, flags=re.S).rstrip('\n')
    L += '\n- [Press kit and fact sheet](' + BASE + '/press/)\n' if 'press/' not in L else '\n'
    L += '\n## Guides (answers)\n' + ''.join(f'- [{p["h1"]}]({BASE}/guides/{p["slug"]}/): {p["answer"]}\n' for p in pages if p['lang'] == 'en')
    for p in pages:
        if p['lang'] != 'en':
            L += f'- [{p["lang"]}] [{p["h1"]}]({BASE}/guides/{p["slug"]}/): {p["answer"]}\n'
    open(lf, 'w', encoding='utf-8').write(L)
    rb = os.path.join(SITE, 'robots.txt'); r = open(rb).read()
    if 'sitemap-guides.xml' not in r: open(rb, 'w').write(r.rstrip('\n') + f'\nSitemap: {BASE}/sitemap-guides.xml\n')
    print('built', len(pages), 'guides:', ', '.join(p['slug'] for p in pages))

main()
