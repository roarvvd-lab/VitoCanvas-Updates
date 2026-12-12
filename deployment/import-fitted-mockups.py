#!/usr/bin/env python3
"""Import an owner-reviewed ratio-locked protected preview bundle, never original artwork."""
import argparse,base64,hashlib,json,math,pathlib,runpy,struct,tempfile
tool=runpy.run_path(str(pathlib.Path(__file__).with_name('apply-print-placements.py')))
require=tool['require']
COLORS={"#17181c","#f4f3ed","#8b8d91","#414248","#ba2634","#74283e","#2456b1","#25334d","#265740","#633a82","#c3a88b","#d8a52a"}
def geometry(g):
    require(isinstance(g,dict),"Missing fitting geometry")
    source,zone,fit,k=(g.get(v) for v in ("sourceBounds","zone","fit","scale"))
    require(isinstance(source,list) and len(source)==2 and isinstance(zone,list) and len(zone)==4 and isinstance(fit,list) and len(fit)==2,"Invalid geometry")
    require(all(type(v) in (int,float) and math.isfinite(v) and v>0 for v in source+zone+fit+[k]),"Invalid dimensions")
    require(k<=1 and math.isclose(k,min(1,zone[2]/source[0],zone[3]/source[1]),rel_tol=1e-10),"Scale exceeds proportional fit")
    require(all(math.isclose(a,b*k,rel_tol=1e-10) for a,b in zip(fit,source)),"Artwork aspect ratio changed")
    require(fit[0]<=zone[2]+1e-8 and fit[1]<=zone[3]+1e-8,"Artwork exceeds print bounds")
    require(zone[0]-zone[2]/2>=0 and zone[1]-zone[3]/2>=0 and zone[0]+zone[2]/2<=560 and zone[1]+zone[3]/2<=560,"Print zone outside preview")
def jpeg(s):
    require(isinstance(s,str) and s.startswith("data:image/jpeg;base64,") and len(s)<=400023,"Invalid protected JPEG")
    b=base64.b64decode(s[23:],validate=True)
    require(b[:2]==b"\xff\xd8" and b[-2:]==b"\xff\xd9","Invalid JPEG framing")
    p=2
    while p+4<len(b):
        require(b[p]==255,"Invalid JPEG segment")
        while p<len(b) and b[p]==255:p+=1
        m=b[p];p+=1
        if m in (217,218):break
        n=int.from_bytes(b[p:p+2],"big")
        require(n>=2 and p+n<=len(b),"Invalid JPEG length")
        if m in (192,193,194,195,197,198,199,201,202,203,205,206,207):
            require(struct.unpack(">HH",b[p+3:p+7])==(560,560),"Preview must be 560 by 560")
            return
        p+=n
    raise ValueError("JPEG dimensions missing")
def encode(doc):return json.dumps(doc,ensure_ascii=True,separators=(",",":")).encode()
def prepare(catalog,doc):
    require(doc.get("format")=="vitocanvas-fitted-mockups-v2","Use the ratio-locked studio export")
    require(doc.get("catalogFingerprint")==tool["fingerprint"](catalog["items"]),"Catalog changed")
    result=tool["apply_assignments"](catalog,doc["assignments"])
    by_id={p["designId"]:p for p in result["items"]}
    payloads={}
    seen=set()
    for row in doc["items"]:
        did=row["designId"];require(did in by_id and did not in seen,"Unknown or duplicate design")
        seen.add(did);p=by_id[did]
        require(row["title"]==p["title"] and row["collection"]==p["collection"],"Artwork identity mismatch")
        previews=row["placementPreviews"];geo=row["geometry"]
        require(set(previews)==set(p["printPlacements"])==set(geo) and previews,"Missing assigned placements")
        assets={}
        for place,colors in previews.items():
            geometry(geo[place]);require(set(colors)==COLORS,"Missing garment color")
            for v in colors.values():jpeg(v)
            payload=encode({"designId":did,"title":p["title"],"collection":p["collection"],"placement":place,"previews":colors})
            digest=hashlib.sha256(payload).hexdigest()[:16]
            path=f"placement-parts/{did}-{place}-{digest}.json";payloads[path]=payload;assets[place]=path
        p["placementAssets"]=assets;p["placementPreviewVerified"]=True
    for p in result["items"]:
        if p["designId"] in seen:continue
        p["placementAssets"]={k:v for k,v in p.get("placementAssets",{}).items() if k in p["printPlacements"]}
        p["placementPreviewVerified"]=bool(p["printPlacements"]) and set(p["placementAssets"])==set(p["printPlacements"])
    return result,payloads
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("bundle",type=pathlib.Path);parser.add_argument("--root",type=pathlib.Path,default=pathlib.Path("cloud-showroom"));a=parser.parse_args()
    root=a.root;manifest=root/"catalog.json";catalog=json.loads(manifest.read_text());result,payloads=prepare(catalog,json.loads(a.bundle.read_text()))
    for path,data in payloads.items():
        target=root/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
    with tempfile.NamedTemporaryFile(dir=root,delete=False) as f:f.write(encode(result));temp=pathlib.Path(f.name)
    temp.replace(manifest);print(f"Prepared {len(payloads)} placement-specific sets. Review before publishing.")
if __name__=="__main__":main()
