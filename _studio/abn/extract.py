# Get Fixed: pull the ABN bulk extract (data.gov.au, CC BY 3.0 AU) and keep active Sydney businesses.
# Output: abn_sydney.tsv.gz  abn, status, entity_type, legal_name, other_names (|), postcode, acn, gst
import glob, gzip, io, json, sys, urllib.request, zipfile
import xml.etree.ElementTree as ET

API = "https://data.gov.au/data/api/3/action/package_show?id=5bd7fcab-e315-42cb-8daf-50b7efc2027e"
def syd(pc):
    try: p = int(pc)
    except: return False
    return 2000 <= p <= 2234 or 2555 <= p <= 2574 or 2740 <= p <= 2786

pkg = json.load(urllib.request.urlopen(API, timeout=60))["result"]
zips = [r["url"] for r in pkg["resources"] if r.get("url", "").lower().endswith(".zip")]
print("resources:", zips, flush=True)
kept = seen = 0
with gzip.open("abn_sydney.tsv.gz", "wt", encoding="utf-8") as out:
    for url in zips:
        fn = url.rsplit("/", 1)[-1]
        urllib.request.urlretrieve(url, fn)
        with zipfile.ZipFile(fn) as z:
            for name in z.namelist():
                if not name.lower().endswith(".xml"): continue
                with z.open(name) as f:
                    for ev, el in ET.iterparse(f, events=("end",)):
                        if el.tag != "ABR": continue
                        seen += 1
                        a = el.find("ABN")
                        st = el.findtext(".//BusinessAddress/AddressDetails/State") or ""
                        pc = el.findtext(".//BusinessAddress/AddressDetails/Postcode") or ""
                        if a is not None and a.get("status") == "ACT" and st == "NSW" and syd(pc):
                            ind = el.find(".//LegalEntity/IndividualName")
                            if ind is not None:
                                legal = " ".join(x.text for x in ind if x.tag in ("GivenName", "FamilyName") and x.text)
                            else:
                                legal = el.findtext(".//MainEntity/NonIndividualName/NonIndividualNameText") or ""
                            others = [n.text for n in el.findall(".//OtherEntity/NonIndividualName/NonIndividualNameText") if n.text]
                            g = el.find("GST")
                            row = [a.text or "", a.get("status"), el.findtext(".//EntityTypeInd") or "", legal, "|".join(others), pc,
                                   el.findtext("ASICNumber") or "", (g.get("status") if g is not None else "")]
                            out.write("\t".join(s.replace("\t", " ").replace("\n", " ") for s in row) + "\n"); kept += 1
                        el.clear()
        import os; os.remove(fn)
        print(fn, "seen", seen, "kept", kept, flush=True)
print("done seen", seen, "kept", kept)
