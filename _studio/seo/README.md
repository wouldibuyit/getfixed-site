# Search pages ("best [trade] in [suburb]")

Built 25 Dec 2026 so Google and AI search (ChatGPT, Perplexity, Claude, Gemini) can find Get Fixed for searches like
"best plumber in Bondi", "who's the best electrician in the Eastern Suburbs", "tradies in Manly".

Rebuild: `python3 _studio/seo/build_best.py` (about 20 s). It writes
- `/tradies/` and `/tradies/<suburb>/`
- `/<trade>/`, `/<trade>/area/<area>/`, `/<trade>/<suburb>/`
- `sitemap-tradies.xml` (listed in robots.txt) and `llms_section.md` (added to llms.txt by the articles build)

Rules
- A page is only made where Get Fixed's own ranking (`fix_top3`) has a full top 3. No made-up picks.
- No Google star ratings or review counts are stored on these static pages (Google's terms don't allow storing Places data). The live app shows them.
- Licence wording is from NSW Fair Trading / nsw.gov.au: specialist work (plumbing, drainage, gasfitting, electrical wiring, air con and refrigeration) always needs a licence; other residential building work over $5,000 (incl GST) needs a contractor licence.
- Trades and the problem used to rank each are in `trades.py`. `core=1` trades get suburb pages; the rest get Sydney and region pages.

Data (not in git, `data/` is ignored): pull fresh with execute_sql on Supabase project ingvyewtalnxpykkjwqm, 4 trades per call (more times out):

    with t(trade,prob) as (values ('plumber','blocked-drain'), ...),
    s as (select a.id area, x.sub from areas a cross join lateral (select unnest(a.suburbs) sub union all select null) x)
    select json_agg(json_build_array(t.trade, s.area, s.sub,
     (select json_build_array(count(*), count(*) filter(where passed_gates)) from fix_score_candidates(t.prob,s.area,s.sub,t.trade)),
     (select json_agg(json_build_array(f.business_name, tr.suburb, f.reason, round(tr.lat::numeric,4), round(tr.lng::numeric,4)) order by f.rank)
        from fix_top3(t.prob,s.area,s.sub,'value',t.trade) f join tradies tr on tr.id=f.tradie_id))) r
    from t cross join s;

Concatenate all rows into `data/top3.json`. `data/static.json` = prices, areas (with suburbs), problems, suburb coords.
Set SEO_DATE / SEO_ISO to the data date when rebuilding.
