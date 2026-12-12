#!/usr/bin/env python3
"""Apply an owner-approved Print Placement Studio export to the public index only.
Usage: python deployment/apply-print-placements.py ASSIGNMENTS.json [--catalog PATH]
No artwork, garment previews, prices, owner files or collection paths are changed.
"""
import argparse
import copy
import json
import pathlib
import re
import tempfile

PLACEMENTS={"unassigned","left-chest","right-chest","center-chest","full-front","full-back","sleeve"}
FRONT={"left-chest","right-chest","center-chest","full-front"}

def require(condition,message):
    if not condition:
        raise ValueError(message)

def fingerprint(items):
    s=json.dumps([[x["collection"],x["title"]] for x in items],ensure_ascii=False,separators=(",",":"))
    h=2166136261
    encoded=s.encode("utf-16-le")
    for n in range(0,len(encoded),2):
        v=int.from_bytes(encoded[n:n+2],"little")
        h=((h^v)*16777619)&0xffffffff
    return f"{h:08x}"

def compatible(a,b):
    return (a in FRONT and b=="full-back") or (b in FRONT and a=="full-back")

def apply_assignments(catalog,doc):
    require(catalog.get("format")==1 and catalog.get("mode")=="browse-only","Not a protected public catalog")
    items=catalog["items"]
    require(doc.get("format") in {"vitocanvas-print-placement-v1","vitocanvas-print-placement-v2"},"Unsupported placement export")
    multi=doc["format"]=="vitocanvas-print-placement-v2"
    require(doc.get("catalogFingerprint")==fingerprint(items),"Catalog has changed; review assignments again")
    old={x["designId"]:x for x in items}
    require(len(old)==len(items) and all(re.fullmatch(r"VC-[0-9]{3,}",x) for x in old),"Invalid catalog IDs")
    assignments=doc.get("items")
    require(isinstance(assignments,list) and len(assignments)==len(items),"Assignment count does not match catalog")
    updated={}
    for r in assignments:
        design_id=r.get("designId")
        require(design_id in old and design_id not in updated,"Unknown or duplicate design ID")
        p=old[design_id]
        require(r.get("title")==p["title"] and r.get("collection")==p["collection"],"Artwork identity mismatch")
        if multi:
            placement=r.get("printPlacements")
            require(isinstance(placement,list) and all(isinstance(v,str) and v in PLACEMENTS-{"unassigned"} for v in placement) and len(set(placement))==len(placement),"Invalid print placements")
        else:
            value=r.get("printPlacement")
            require(value in PLACEMENTS,"Invalid print placement")
            placement=[] if value=="unassigned" else [value]
        match=r.get("matchingDesignId")
        require(match is None or isinstance(match,str),"Invalid matching design ID")
        updated[design_id]=(placement,match)
    for design_id,(placement,match) in updated.items():
        if match is not None:
            require(match!=design_id and match in updated,"Unknown or self-linked matching artwork")
            require(old[design_id]["collection"]==old[match]["collection"],"Matching artwork must belong to the same brand")
            require(updated[match][1]==design_id and any(compatible(a,b) for a in placement for b in updated[match][0]),"Matching artwork must be reciprocal and complementary")
    result=copy.deepcopy(catalog)
    for p in result["items"]:
        placement,match=updated[p["designId"]]
        previous=p.get("printPlacements",[] if p.get("printPlacement","unassigned")=="unassigned" else [p["printPlacement"]])
        if previous!=placement or p.get("matchingDesignId")!=match:
            p["placementPreviewVerified"]=False
        p["printPlacements"]=placement
        p["printPlacement"]=placement[0] if placement else "unassigned"
        p["matchingDesignId"]=match
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assignments",type=pathlib.Path)
    parser.add_argument("--catalog",type=pathlib.Path,default=pathlib.Path("cloud-showroom/catalog.json"))
    args=parser.parse_args()
    original=json.loads(args.catalog.read_text(encoding="utf-8"))
    result=apply_assignments(original,json.loads(args.assignments.read_text(encoding="utf-8")))
    # Write atomically only after complete validation.
    with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=args.catalog.parent,delete=False) as f:
        json.dump(result,f,ensure_ascii=False,separators=(",",":"))
        f.write("\n")
        temp=pathlib.Path(f.name)
    temp.replace(args.catalog)
    print(f"Applied {sum(x['printPlacement']!='unassigned' for x in result['items'])} placements and {sum(x['matchingDesignId'] is not None for x in result['items'])//2} matching sets. Review before publication.")

if __name__=="__main__":
    main()
