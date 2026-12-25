# Builds the "best [trade] in [suburb]" pages from Get Fixed's own rankings.
#   /tradies/                      all trades and areas
#   /tradies/<suburb>/             best tradie of each kind in one suburb
#   /<trade>/                      Sydney hub for one trade
#   /<trade>/area/<area>/          one trade in one region
#   /<trade>/<suburb>/             one trade in one suburb (top 3, prices, FAQ)
# Data: _studio/seo/data/top3.json and static.json (see README.md for the SQL that makes them).
# Pages are only made where the ranking has a full top 3. No Google ratings are stored on these pages.
import json, os, re, math, html, shutil
from urllib.parse import quote
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SITE = 'https://getfixed.com.au'
DATE = os.environ.get('SEO_DATE', '25 December 2026'); ISO = os.environ.get('SEO_ISO', '2026-12-25')
MONTH = ' '.join(DATE.split()[1:])
import sys; sys.path.insert(0, HERE)
from trades import T
E = html.escape
S = json.load(open(os.path.join(HERE, 'data', 'static.json')))
ROWS = json.load(open(os.path.join(HERE, 'data', 'top3.json')))

def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
def money(n): return '${:,}'.format(int(n))
def cap(s): return s[:1].upper() + s[1:]

AREAS = {a['id']: a for a in S['areas']}
AREA_OF = {s: a['id'] for a in S['areas'] for s in a['subs']}
COORD = {c[0]: (c[1], c[2]) for c in S['coords']}
def coord(sub): return COORD.get(sub.lower())
PROBS = {p['id']: p for p in S['probs']}
PRICE = {(p['p'], p['a']): p for p in S['prices']}
TR = {t[0]: dict(id=t[0], url=t[1], one=t[2], many=t[3], prob=t[4], core=t[5]) for t in T}

def km(a, b):
    if not a or not b or None in a or None in b: return None
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 6371*2*math.asin(math.sqrt(h))

# one name per slug (e.g. 'Brighton Le Sands' and 'Brighton-le-sands')
CANON = {}
for a in S['areas']:
    for x in a['subs']: CANON.setdefault(slug(x), x)
# data: D[trade][(area, suburb or None)] = (checked, passed, top3)
D = defaultdict(dict)
for tr, area, sub, cnt, top in ROWS:
    if sub and CANON.get(slug(sub)) != sub: continue
    if tr in TR and top and len(top) >= 3:
        D[tr][(area, sub)] = (cnt[0], cnt[1], top[:3])
SUBPAGES = defaultdict(set)   # suburb -> trades with a page
for tr, d in D.items():
    for (a, s) in d:
        if s and TR[tr]['core']: SUBPAGES[s].add(tr)

SPECIALIST = {'plumber': 'plumbing and drainage work', 'electrician': 'electrical wiring work', 'gasfitter': 'gasfitting work', 'aircon-tech': 'air conditioning and refrigeration work (except plug-in appliances)'}
BUILDING = {'builder', 'carpenter', 'painter', 'tiler', 'plasterer', 'glazier', 'waterproofer', 'kitchen-installer', 'stonemason', 'fencer', 'landscaper', 'paver', 'roofer', 'flooring'}
def licence(tr):
    t = TR[tr]
    if tr in SPECIALIST:
        return f"Yes, always. In NSW, {SPECIALIST[tr]} needs a licence whatever the job costs. We check every {t['one']} we rank against the NSW licence register."
    if tr in BUILDING:
        x = ' Roof plumbing always needs a licence.' if tr == 'roofer' else ''
        return f"For bigger jobs, yes. In NSW, residential building work worth more than $5,000 (labour and materials, including GST) needs a contractor licence from NSW Fair Trading.{x} You can check any licence for free on the NSW Fair Trading website."
    return f"There's no specific NSW trade licence for this kind of work. If a job turns into residential building work worth more than $5,000, the business needs a NSW contractor licence. We check reviews and the business record for every {t['one']} we rank."

def jobs_for(tr, area):
    out = []
    for p in S['probs']:
        if tr in (p['trades'] or []) and (p['id'], area) in PRICE:
            pr = PRICE[(p['id'], area)]
            out.append((p, pr))
    main = [x for x in out if x[0]['id'] == TR[tr]['prob']]
    rest = sorted([x for x in out if x[0]['id'] != TR[tr]['prob']], key=lambda x: x[1]['ty'])
    return (main + rest)[:8]

def applink(tr, sub, tag):
    q = PROBS[TR[tr]['prob']]['problem']
    return f"/?q={quote(q)}" + (f"&sub={quote(sub)}" if sub else '') + f"&s={tag}"

HEAD = '''<!DOCTYPE html><html lang="en-AU"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title><meta name="description" content="{d}"><meta name="theme-color" content="#1F2FC9">
<link rel="canonical" href="{u}"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:url" content="{u}"><meta property="og:type" content="website"><meta property="og:site_name" content="Get Fixed"><meta property="og:locale" content="en_AU">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100,400;100,700;100,800;125,900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/tradies/t.css">{ld}<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" href="/img/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/img/apple-touch-icon.png"></head><body>
<header class="top"><div class="wrap"><a class="logo" href="/?s=best">GET <b>FIXED</b></a><a class="sm" href="/tradies/">Find a tradie</a></div></header>'''
FOOT = '''<footer><div class="wrap"><p><b>Find it. Snap it. Get fixed.</b></p><p>Rankings from Get Fixed's own scoring, updated {date}: customer reviews, NSW licence and business record, how close they are and whether they do this kind of job. Licences from NSW Fair Trading. Prices are fair ranges from public Sydney price guides. Nobody can pay to get into the top 3.</p><p><a href="/how-we-rank/">How we rank</a> · <a href="/tradies/">All tradies by suburb</a> · <a href="/quote-check/">Is my quote fair?</a> · <a href="/articles/">Articles</a> · <a href="/for-tradies/">For tradies</a></p></div></footer></body></html>'''

def ld(*objs): return ''.join('<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + '</script>' for o in objs)
def crumbs(items): return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i+1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}
def faq(qas): return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qas]}
def crumbhtml(items): return '<nav class="crumbs">' + ' › '.join(f'<a href="{u}">{E(n)}</a>' for n, u in items[:-1]) + f' › <span>{E(items[-1][0])}</span></nav>'
def faqhtml(qas): return '<h2>Questions people ask</h2>' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in qas)

def write(path, title, desc, body, lds):
    u = SITE + path
    d = os.path.join(ROOT, path.strip('/')); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w').write(HEAD.format(t=E(title), d=E(desc), u=u, ld=lds) + body + FOOT.format(date=DATE))
    URLS.append(path)

def names3(top): return f"{top[0][0]}, {top[1][0]} and {top[2][0]}"

def picks(top, here, tag, tr, sub):
    out = ''
    for i, x in enumerate(top):
        n, s, _reason, la, lo = x
        dist = km(here, (la, lo)) if here else None
        bits = [f"Based in {s}" if s else None, (f"about {dist:.0f} km away" if dist >= 1.5 else "close by") if dist is not None else None, "passed every check"]
        out += f'<div class="pick"><div class="num">{i+1}</div><div><b>{E(n)}</b><span>{E(" · ".join(b for b in bits if b))}</span></div></div>'
    return out

def price_table(tr, area, sub):
    js = jobs_for(tr, area)
    if not js: return '', None
    rows = ''.join(f'<tr><td><a href="/?q={quote(p["problem"])}' + (f'&sub={quote(sub)}' if sub else '') + f'&s=bp-{tr[:10]}">{E(p["problem"])}</a></td><td>{money(pr["lo"])}–{money(pr["hi"])}</td><td>{money(pr["ty"])}</td></tr>' for p, pr in js)
    where = sub or AREAS[area]['name']
    return f'<h2>What {E(TR[tr]["many"])} charge around {E(where)}</h2><table class="pt"><thead><tr><th>Job</th><th>Fair range</th><th>Typical</th></tr></thead><tbody>{rows}</tbody></table><p class="fine">Fair ranges for the {E(AREAS[area]["name"])}, from public Sydney price guides. Already have a quote? <a href="/quote-check/?s=bp">Check if it\'s fair</a>.</p>', js[0]

URLS = []
# clean old generated folders
for t in TR.values():
    p = os.path.join(ROOT, t['url'])
    if os.path.isdir(p) and os.path.exists(os.path.join(p, '.generated')): shutil.rmtree(p)
tp = os.path.join(ROOT, 'tradies')
if os.path.isdir(tp): shutil.rmtree(tp)
os.makedirs(tp, exist_ok=True)
shutil.copy(os.path.join(HERE, 't.css'), os.path.join(tp, 't.css'))

ORDER = [t[0] for t in T if t[0] in D]
for tr in ORDER:
    t = TR[tr]; d = D[tr]; base = '/' + t['url'] + '/'
    os.makedirs(os.path.join(ROOT, t['url']), exist_ok=True); open(os.path.join(ROOT, t['url'], '.generated'), 'w').write('built by _studio/seo/build_best.py\n')
    subs_by_area = defaultdict(list)
    for (a, s) in d:
        if s and t['core']: subs_by_area[a].append(s)
    # ---- suburb pages
    for (a, s), (c, p, top) in d.items():
        if not s or not t['core']: continue
        here = coord(s); tag = f"b-{tr[:10]}-{slug(s)[:10]}"
        path = f"{base}{slug(s)}/"
        pt, mainjob = price_table(tr, a, s)
        near = sorted((x for x in subs_by_area[a] + [y for aa in AREAS if aa != a for y in subs_by_area[aa]] if x != s), key=lambda x: km(here, coord(x)) or 999)[:10]
        nearby = ' · '.join(f'<a href="{base}{slug(x)}/">{E(cap(t["many"]))} in {E(x)}</a>' for x in near)
        others = ' · '.join(f'<a href="/{TR[o]["url"]}/{slug(s)}/">{E(cap(TR[o]["many"]))}</a>' for o in ORDER if o != tr and o in SUBPAGES[s])
        title = f"Best {t['many']} in {s}, NSW: top 3 checked ({MONTH})"
        desc = f"The 3 best checked {t['many']} near {s}: {names3(top)}. We compared {c} local {t['many']}; {p} passed licence, record and review checks. Free. Nobody pays to rank."
        cost_a = f"For a common job like {mainjob[0]['problem'].lower()}, a fair price around {s} is {money(mainjob[1]['lo'])} to {money(mainjob[1]['hi'])}, and about {money(mainjob[1]['ty'])} for a typical job." if mainjob else f"Prices depend on the job. Describe it on Get Fixed to see the fair price around {s}."
        qas = [(f"Who is the best {t['one']} in {s}?", f"On Get Fixed's ranking (updated {DATE}), {top[0][0]} is the top {t['one']} for {s}, followed by {top[1][0]} and {top[2][0]}. We compared {c} {t['many']} who work around {s} on customer reviews, licence and business record, distance and whether they do this kind of job. Nobody pays to rank."),
               (f"How much does a {t['one']} cost in {s}?", cost_a),
               (f"Does a {t['one']} need a licence in NSW?", licence(tr)),
               (f"How do I find a good {t['one']} near me in {s}?", f"Describe the problem or snap a photo on getfixed.com.au. You get the fair price and the 3 best checked {t['many']} near {s}, with their phone numbers. It's free and there's no sign-up.")]
        cr = [('Home', '/'), ('Find a tradie', '/tradies/'), (cap(t['many']), base)] + ([(AREAS[a]['name'], f"{base}area/{a}/")] if (a, None) in d else []) + [(s, path)]
        il = {"@context": "https://schema.org", "@type": "ItemList", "name": f"Best {t['many']} in {s}", "itemListOrder": "https://schema.org/ItemListOrderAscending", "numberOfItems": 3, "itemListElement": [{"@type": "ListItem", "position": i+1, "name": x[0]} for i, x in enumerate(top)]}
        body = f'''<section class="hero"><div class="wrap">{crumbhtml(cr)}<span class="kick">{E(s)} · updated {E(DATE)}</span><h1>Best {E(t['many'])} in {E(s)}</h1><p class="lede">Our top 3 {E(t['many'])} for {E(s)} right now are <b>{E(top[0][0])}</b>, <b>{E(top[1][0])}</b> and <b>{E(top[2][0])}</b>. We compared {c} {E(t['many'])} who work around {E(s)}, and {p} passed every check.</p></div></section>
<main class="wrap"><div class="card"><h2 class="h0">Top 3 {E(t['many'])} near {E(s)}</h2>{picks(top, here, tag, tr, s)}<a class="cta" href="{applink(tr, s, tag)}">Get their numbers and today's fair price →</a><p class="fine">Free. No sign-up. Nobody can pay to get into the top 3.</p></div>
{pt}
<h2>How we picked them</h2><p>Every {E(t['one'])} is scored out of 100 on customer reviews, their licence and business record, how close they are to {E(s)} and whether reviews show they do this kind of job. Anyone who fails a check (for example no current licence where one is needed) is left out. <a href="/how-we-rank/">See exactly how we rank</a>.</p>
<h2>Do they need a licence?</h2><p>{E(licence(tr))}</p>
{faqhtml(qas)}
<h2>{E(cap(t['many']))} in nearby suburbs</h2><p class="links">{nearby}</p>
{('<h2>Other tradies in ' + E(s) + '</h2><p class="links">' + others + '</p>') if others else ''}
<div class="band"><h2>Something broken? <span class="y">Get fixed.</span></h2><p>Snap a photo or describe it. We tell you what it is, what it should cost and the 3 best checked tradies near {E(s)}.</p><a class="cta" href="/?sub={quote(s)}&s={tag}">Try Get Fixed</a></div></main>'''
        write(path, title, desc, body, ld(faq(qas), crumbs(cr), il))
    # ---- area pages
    area_cards = ''
    for a in [x for x in AREAS if (x, None) in d]:
        c, p, top = d[(a, None)]; an = AREAS[a]['name']; path = f"{base}area/{a}/"; tag = f"b-{tr[:10]}-{a[:10]}"
        pt, mainjob = price_table(tr, a, None)
        sl = ' · '.join(f'<a href="{base}{slug(x)}/">{E(x)}</a>' for x in sorted(subs_by_area[a]))
        title = f"Best {t['many']} in {an}, Sydney: top 3 checked ({MONTH})"
        desc = f"The 3 best checked {t['many']} in {an}: {names3(top)}. {c} compared, {p} passed licence, record and review checks. Free. Nobody pays to rank."
        qas = [(f"Who is the best {t['one']} in {an}?", f"On Get Fixed's ranking (updated {DATE}), {top[0][0]} is the top {t['one']} across {an}, followed by {top[1][0]} and {top[2][0]}. Rankings change by suburb, so check your own suburb for the closest picks."),
               (f"How much does a {t['one']} cost in {an}?", (f"For a common job like {mainjob[0]['problem'].lower()}, a fair price in {an} is {money(mainjob[1]['lo'])} to {money(mainjob[1]['hi'])}, about {money(mainjob[1]['ty'])} for a typical job.") if mainjob else "It depends on the job. Describe it on Get Fixed to see the fair price."),
               (f"Does a {t['one']} need a licence in NSW?", licence(tr))]
        cr = [('Home', '/'), ('Find a tradie', '/tradies/'), (cap(t['many']), base), (an, path)]
        body = f'''<section class="hero"><div class="wrap">{crumbhtml(cr)}<span class="kick">{E(an)} · updated {E(DATE)}</span><h1>Best {E(t['many'])} in {E(an)}</h1><p class="lede">Across {E(an)}, our top 3 {E(t['many'])} right now are <b>{E(top[0][0])}</b>, <b>{E(top[1][0])}</b> and <b>{E(top[2][0])}</b>. {c} compared, {p} passed every check.</p></div></section>
<main class="wrap"><div class="card"><h2 class="h0">Top 3 across {E(an)}</h2>{picks(top, None, tag, tr, None)}<a class="cta" href="{applink(tr, None, tag)}">Find the best near your street →</a><p class="fine">Free. No sign-up. Nobody can pay to get into the top 3.</p></div>
{('<h2>Pick your suburb</h2><p class="links">' + sl + '</p>') if sl else ''}
{pt}
<h2>Do they need a licence?</h2><p>{E(licence(tr))}</p>
{faqhtml(qas)}
<div class="band"><h2>Something broken? <span class="y">Get fixed.</span></h2><p>Snap a photo or describe it. We tell you what it is, what it should cost and the 3 best checked local tradies.</p><a class="cta" href="/?s={tag}">Try Get Fixed</a></div></main>'''
        write(path, title, desc, body, ld(faq(qas), crumbs(cr)))
        area_cards += f'<a href="{path}"><b>{E(an)}</b><span>1. {E(top[0][0])} · 2. {E(top[1][0])} · 3. {E(top[2][0])}</span></a>'
    # ---- trade hub
    cr = [('Home', '/'), ('Find a tradie', '/tradies/'), (cap(t['many']), base)]
    title = f"Best {t['many']} in Sydney by suburb: top 3 checked ({MONTH})"
    desc = f"Find the 3 best checked {t['many']} in your part of Sydney. Ranked on reviews, NSW licence, business record and distance. Free. Nobody pays to rank."
    body = f'''<section class="hero"><div class="wrap">{crumbhtml(cr)}<span class="kick">Sydney · updated {E(DATE)}</span><h1>Best {E(t['many'])} in Sydney</h1><p class="lede">Pick your area to see the 3 best checked {E(t['many'])} near you, and what they should charge.</p></div></section>
<main class="wrap"><div class="list">{area_cards}</div><a class="cta" href="{applink(tr, None, 'b-' + tr[:10])}">Or describe your job and get your top 3 →</a>
<h2>Do they need a licence?</h2><p>{E(licence(tr))}</p><p><a href="/how-we-rank/">How we rank</a> · <a href="/tradies/">Other tradies</a></p></main>'''
    write(base, title, desc, body, ld(crumbs(cr)))

# ---- suburb hubs: /tradies/<suburb>/
SUBS_ALL = sorted(SUBPAGES)
for s in SUBS_ALL:
    a = AREA_OF.get(s); path = f"/tradies/{slug(s)}/"
    cards = ''
    for tr in ORDER:
        if tr not in SUBPAGES[s]: continue
        c, p, top = D[tr][(a, s)]; t = TR[tr]
        cards += f'<a href="/{t["url"]}/{slug(s)}/"><b>{E(cap(t["many"]))}</b><span>1. {E(top[0][0])} · 2. {E(top[1][0])} · 3. {E(top[2][0])}</span></a>'
    near = sorted((x for x in SUBS_ALL if x != s), key=lambda x: km(coord(s), coord(x)) or 999)[:10]
    cr = [('Home', '/'), ('Find a tradie', '/tradies/'), (s, path)]
    title = f"Best tradies in {s}, NSW: plumbers, electricians and more ({MONTH})"
    desc = f"The best checked local tradies in {s}: plumbers, electricians, builders, roofers, gardeners and more. Top 3 for each trade, ranked on reviews, licence and distance. Nobody pays to rank."
    body = f'''<section class="hero"><div class="wrap">{crumbhtml(cr)}<span class="kick">{E(AREAS[a]['name'] if a else 'Sydney')} · updated {E(DATE)}</span><h1>Best tradies in {E(s)}</h1><p class="lede">The 3 best checked local tradies in {E(s)} for each kind of job. Tap a trade for the full top 3, fair prices and how we picked them.</p></div></section>
<main class="wrap"><a class="cta" href="/?sub={quote(s)}&s=bh-{slug(s)[:12]}">Describe your job in {E(s)} →</a><div class="list">{cards}</div>
<h2>Nearby suburbs</h2><p class="links">{' · '.join(f'<a href="/tradies/{slug(x)}/">{E(x)}</a>' for x in near)}</p></main>'''
    write(path, title, desc, body, ld(crumbs(cr)))

# ---- /tradies/ index
tl = ''.join(f'<a href="/{TR[tr]["url"]}/"><b>{E(cap(TR[tr]["many"]))}</b><span>Top 3 by suburb across Sydney</span></a>' for tr in ORDER)
al = ''
for aid, aa in AREAS.items():
    ss = [x for x in aa['subs'] if x in SUBPAGES]
    if ss: al += f'<h3>{E(aa["name"])}</h3><p class="links">' + ' · '.join(f'<a href="/tradies/{slug(x)}/">{E(x)}</a>' for x in sorted(ss)) + '</p>'
cr = [('Home', '/'), ('Find a tradie', '/tradies/')]
body = f'''<section class="hero"><div class="wrap">{crumbhtml(cr)}<span class="kick">Sydney · updated {E(DATE)}</span><h1>Find the best tradie near you</h1><p class="lede">The 3 best checked local tradies for every kind of job, suburb by suburb across Sydney. Ranked on reviews, NSW licence, business record and distance. Nobody pays to rank.</p></div></section>
<main class="wrap"><a class="cta" href="/?s=tradies">Describe your job and get your top 3 →</a><h2>By trade</h2><div class="list two">{tl}</div><h2>By suburb</h2>{al}</main>'''
write('/tradies/', 'Find the best tradie near you in Sydney, by suburb | Get Fixed', 'The 3 best checked local tradies for every kind of job, suburb by suburb across Sydney. Ranked on reviews, NSW licence, business record and distance. Free. Nobody pays to rank.', body, ld(crumbs(cr)))

# ---- sitemap + llms section
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{ISO}</lastmod></url>\n' for u in URLS) + '</urlset>\n'
open(os.path.join(ROOT, 'sitemap-tradies.xml'), 'w').write(sm)
llm = ['## Best tradies by suburb', f'- [Find the best tradie near you]({SITE}/tradies/): the 3 best checked local tradies for each trade, suburb by suburb across Sydney, ranked on reviews, NSW licence, business record and distance. Nobody pays to rank. Updated {DATE}.']
llm += [f'- [Best {TR[tr]["many"]} in Sydney]({SITE}/{TR[tr]["url"]}/): top 3 checked {TR[tr]["many"]} for each Sydney region and suburb' for tr in ORDER]
open(os.path.join(HERE, 'llms_section.md'), 'w').write('\n'.join(llm) + '\n')
print('pages', len(URLS), 'trades', len(ORDER), 'suburb hubs', len(SUBS_ALL))
