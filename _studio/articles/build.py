# Builds /articles/ (hub + one page per article), the homepage "Guides and answers" cards, sitemap entries and llms.txt.
import json, html, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from articles import ARTICLES
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SITE = 'https://getfixed.com.au'
E = html.escape
HEAD = '''<!DOCTYPE html><html lang="en-AU"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Get Fixed</title><meta name="description" content="{desc}"><meta name="theme-color" content="#1F2FC9">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="{ogtype}"><meta property="og:url" content="{url}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:ital,wdth,wght@0,100,400;0,100,700;0,100,800;0,125,900;1,125,900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/guides/guide.css"><style>
.art h2{{text-transform:none;font-size:25px;line-height:1.15;letter-spacing:-.01em}}
.art p,.art li{{font-size:18px}}.art a{{color:var(--blue);font-weight:700}}
.ans{{background:var(--yel);border-radius:20px;padding:18px 20px;margin:-22px 0 0;position:relative;font-size:19px;font-weight:600}}
.meta{{font-size:15px;opacity:.85;margin-top:6px}}
.cta{{display:block;background:var(--blue);color:#fff!important;text-align:center;font-weight:900;font-size:19px;text-decoration:none;padding:18px;border-radius:16px;margin:28px 0 6px}}
.faq details{{border-top:1px solid var(--line);padding:12px 0}}.faq summary{{font-weight:800;cursor:pointer;font-size:18px}}
.src{{font-size:15px}}.src li{{margin:6px 0}}
.cards{{display:grid;gap:12px;margin:20px 0 40px}}.cards a{{display:block;background:var(--soft);border-radius:16px;padding:16px 18px;text-decoration:none}}
.cards b{{display:block;font-size:19px;line-height:1.25}}.cards span{{display:block;font-size:15px;color:var(--muted);margin-top:4px}}
.cards em{{font-style:normal;font-size:13px;font-weight:800;text-transform:uppercase;letter-spacing:.04em;color:var(--blue)}}
</style>
<script type="application/ld+json">{ld}</script><link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" href="/img/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/img/apple-touch-icon.png"></head><body>
<header class="top"><div class="wrap"><a class="logo" href="/?s=article">GET <b>FIXED</b></a><a class="sm" href="/articles/">Articles</a></div></header>'''
FOOT = '''<footer><div class="wrap"><p><b>Find it. Snap it. Get fixed.</b></p><p>Nobody can pay to get into the top 3.</p><p><a href="/articles/">Articles</a> · <a href="/guides/">Price guides</a> · <a href="/how-we-rank/">How we rank</a> · <a href="/for-tradies/">For tradies</a> · <a href="/#privacy">Privacy</a></p></div></footer></body></html>'''

def dmy(d):
    y, m, dd = d.split('-'); return f"{int(dd)} {['January','February','March','April','May','June','July','August','September','October','November','December'][int(m)-1]} {y}"

def page(a):
    url = f"{SITE}/articles/{a['slug']}/"
    plain = lambda h: re.sub(r'<[^>]+>', '', h)
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": a['title'], "description": a['description'], "datePublished": a['date'], "dateModified": a['date'],
           "author": {"@type": "Organization", "name": "Get Fixed", "url": SITE}, "publisher": {"@type": "Organization", "name": "Get Fixed", "url": SITE},
           "mainEntityOfPage": url, "inLanguage": "en-AU", "about": a['category']},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in a['faq']]}]
    body = [HEAD.format(title=E(a['title']), desc=E(a['description']), url=url, ogtype='article', ld=json.dumps(ld, ensure_ascii=False).replace('</', '<\\/'))]
    body.append(f'<section class="hero"><div class="wrap"><span class="kick">{E(a["category"])}</span><h1 style="text-transform:none;font-size:clamp(30px,7vw,46px);line-height:1.05">{E(a["title"])}</h1><p class="meta">Get Fixed · Updated {dmy(a["date"])}</p></div></section>')
    body.append(f'<main class="wrap art"><p class="ans">{a["intro"]}</p>')
    for h, c in a['sections']:
        body.append(f'<h2>{E(h)}</h2>{c}')
    body.append('<a class="cta" href="/?s=article">Snap or describe your problem: get the fair price and 3 checked local tradies</a><p style="text-align:center;font-size:15px;margin:0">Free. No sign-up. Nobody can pay to get into the top 3.</p>')
    body.append('<h2>Quick answers</h2><div class="faq">' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(ans)}</p></details>' for q, ans in a['faq']) + '</div>')
    if a.get('related'):
        body.append('<h2>Related</h2><div class="cards">' + ''.join(f'<a href="{h}"><b>{E(t)}</b></a>' for t, h in a['related']) + '</div>')
    body.append('<h2>Sources</h2><ul class="src">' + ''.join(f'<li><a href="{h}" rel="noopener">{E(t)}</a></li>' for t, h in a['sources']) + '</ul>')
    body.append('<p class="src">This article is general information, not legal advice. Rules can change, so check the official source for your situation.</p></main>')
    body.append(FOOT)
    return ''.join(body)

arts = sorted(ARTICLES, key=lambda a: a['date'], reverse=True)
for a in arts:
    d = os.path.join(ROOT, 'articles', a['slug']); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w').write(page(a))
# hub
cats = []
for a in arts:
    if a['category'] not in cats: cats.append(a['category'])
ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Get Fixed articles", "url": f"{SITE}/articles/",
      "hasPart": [{"@type": "Article", "headline": a['title'], "url": f"{SITE}/articles/{a['slug']}/"} for a in arts]}
hub = [HEAD.format(title='Home repair answers for Sydney', desc='Plain answers to common Sydney home repair questions: fair prices, NSW licence rules, contracts, renting and when to call a tradie.', url=f'{SITE}/articles/', ogtype='website', ld=json.dumps(ld, ensure_ascii=False))]
hub.append('<section class="hero"><div class="wrap"><span class="kick">Articles</span><h1>Home repair answers</h1><p class="lede">Plain answers for Sydney homes: what it should cost, NSW rules, and when to call a tradie.</p></div></section><main class="wrap art">')
for c in cats:
    hub.append(f'<h2>{E(c)}</h2><div class="cards">' + ''.join(f'<a href="/articles/{a["slug"]}/"><b>{E(a["title"])}</b><span>{E(a["description"])}</span></a>' for a in arts if a['category'] == c) + '</div>')
hub.append('<p class="src">Looking for prices by suburb? See our <a href="/guides/">price guides</a>.</p></main>' + FOOT)
open(os.path.join(ROOT, 'articles', 'index.html'), 'w').write(''.join(hub))
# homepage cards (between markers)
p = os.path.join(ROOT, 'index.html'); s = open(p).read()
cards = ''.join(f'<a href="/articles/{a["slug"]}/"><em>{E(a["category"])}</em><b>{E(a["title"])}</b></a>' for a in arts[:6])
blk = f'<!--ARTICLES--><section class="artsec"><div class="wrap"><h2>Answers <em>before you call.</em></h2><div class="acards">{cards}</div><a class="allart" href="/articles/">All articles and price guides →</a></div></section><!--/ARTICLES-->'
if '<!--ARTICLES-->' in s:
    s = re.sub(r'<!--ARTICLES-->[\s\S]*?<!--/ARTICLES-->', blk, s)
else:
    i = s.index('<section id="v-home"'); j = s.index('\n</section>', i); s = s[:j] + '\n' + blk + s[j:]
open(p, 'w').write(s)
# sitemap
sm = os.path.join(ROOT, 'sitemap.xml'); x = open(sm).read()
x = re.sub(r'<url><loc>https://getfixed\.com\.au/articles/[^<]*</loc><lastmod>[^<]*</lastmod></url>\n?', '', x)
add = f'<url><loc>{SITE}/articles/</loc><lastmod>{arts[0]["date"]}</lastmod></url>\n' + ''.join(f'<url><loc>{SITE}/articles/{a["slug"]}/</loc><lastmod>{a["date"]}</lastmod></url>\n' for a in arts)
x = x.replace('</urlset>', add + '</urlset>')
open(sm, 'w').write(x)
# llms.txt: a plain summary for AI assistants
L = ['# Get Fixed', '', '> Get Fixed (getfixed.com.au) helps people in Sydney, Australia fix problems at home. Snap or describe a problem and it says what it likely is, what it should cost, and the 3 best checked local tradies. Tradies are checked against the NSW licence register, public records and Google reviews. Nobody can pay to get into the top 3.', '',
     '## Key pages', f'- [Get Fixed home]({SITE}/): describe or snap a home problem and get the fair price and top 3 local tradies', f'- [How we rank]({SITE}/how-we-rank/): how tradies are scored', f'- [Is my quote fair?]({SITE}/quote-check/): free checker: snap or type a tradie quote and see how it compares with the fair Sydney price for that job, what is usually included or extra, and what to ask', f'- [Price guides]({SITE}/guides/): fair prices for common jobs by Sydney suburb', f'- [Find a tradie by suburb]({SITE}/tradies/): the 3 best checked tradies for every trade in every Sydney suburb', f'- [For tradies]({SITE}/for-tradies/)', '', '## Articles']
L += [f'- [{a["title"]}]({SITE}/articles/{a["slug"]}/): {a["description"]}' for a in arts]
extra = os.path.join(ROOT, '_studio', 'seo', 'llms_section.md')
if os.path.exists(extra): L += [''] + open(extra).read().rstrip('\n').split('\n')
open(os.path.join(ROOT, 'llms.txt'), 'w').write('\n'.join(L) + '\n')
print('built', len(arts), 'articles')
