# Look up given ABNs (ABN_LIST env, JSON list) in abn_sydney.tsv.gz; print found rows as JSON.
import gzip, json, os
want = set(json.loads(os.environ.get("ABN_LIST") or "[]"))
out = {}
if want:
    with gzip.open("abn_sydney.tsv.gz", "rt", encoding="utf-8") as f:
        for line in f:
            a = line.split("\t", 1)[0]
            if a in want:
                p = line.rstrip("\n").split("\t"); out[a] = {"type": p[2], "legal": p[3], "names": p[4], "pc": p[5], "acn": p[6]}
print("VERIFY", len(out), "of", len(want))
print("<<<V>>>" + json.dumps(out) + "<<<V>>>")
