# Match tradie names (TRADIE_NAMES env, JSON list) against abn_sydney.tsv.gz. Prints gzip+base64 JSON between markers.
import base64, gzip, json, os, re, collections
STOP = set("pty ltd limited co company services service group and the trust trustee for as nsw sydney australia aust australian & t/a".split())
def toks(s):
    s = re.sub(r"[^a-z0-9 ]", " ", (s or "").lower().replace("&", " and "))
    return [w for w in s.split() if w not in STOP and len(w) > 1]
names = json.loads(os.environ["TRADIE_NAMES"])
T = [toks(n) for n in names]
df = collections.Counter()
rows = []
with gzip.open("abn_sydney.tsv.gz", "rt", encoding="utf-8") as f:
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) < 8: continue
        rows.append(p)
        for nm in [p[3]] + p[4].split("|"):
            for w in set(toks(nm)): df[w] += 1
# key each tradie on its rarest token
key = collections.defaultdict(list)
for i, tk in enumerate(T):
    if tk: key[min(tk, key=lambda w: df.get(w, 0))].append(i)
def strict(s):
    s = re.sub(r"[^a-z0-9 ]", " ", (s or "").lower().replace("&", " and "))
    w = [x for x in s.split() if x not in ("pty", "ltd", "limited", "proprietary", "the", "co", "t", "a", "as")]
    return " ".join(w)
SN = {}
for i, n in enumerate(names): SN.setdefault(strict(n), []).append(i)
exact = collections.defaultdict(list)
best = collections.defaultdict(list)
for p in rows:
    for nm in [p[3]] + p[4].split("|"):
        sn = strict(nm)
        for i in SN.get(sn, []):
            exact[i].append((nm, p[0], p[2], p[3], p[5], p[6]))
        tn = toks(nm); st = set(tn)
        for w in st & key.keys():
            for i in key[w]:
                A = set(T[i]); inter = len(A & st)
                sc = inter / max(len(A), len(st))
                if sc >= 0.6:
                    best[i].append((round(sc, 3), nm, p[0], p[2], p[3], p[5], p[6], p[7], len(p[4].split("|")) if p[4] else 0))
out = {}
for i, c in best.items():
    c.sort(key=lambda x: -x[0]); seen=set(); keep=[]
    for x in c:
        if x[2] in seen: continue
        seen.add(x[2]); keep.append(x)
        if len(keep) == 8: break
    out[i] = keep
ex = {}
for i, c in exact.items():
    seen = {}
    for x in c: seen.setdefault(x[1], x)
    ex[i] = list(seen.values())[:6]
blob = base64.b64encode(gzip.compress(json.dumps({"loose": out, "exact": ex}).encode())).decode()
print("EXACT", len(ex), "unique", sum(1 for v in ex.values() if len(v) == 1))
print("MATCHED", len(out), "of", len(names))
print("<<<BEGIN>>>")
for k in range(0, len(blob), 4000): print(blob[k:k+4000])
print("<<<END>>>")
