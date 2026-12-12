#!/usr/bin/env python3
"""Convert an explicitly approved V11.2 protected customer export into public-only preview sections.
Never publish the source HTML, owner workspace, original artwork, prices or book pages.
Usage: python deployment/import-protected-mockups.py APPROVED_PUBLIC_EXPORT.html
"""
import base64, hashlib, json, pathlib, re, struct, sys
root=pathlib.Path("cloud-showroom")
src=pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
assert re.search(r'<html\b[^>]*\bdata-public-preview=["\x27]protected-v1["\x27]',src,re.I),"Use the protected customer storefront export only"
seeds=re.findall(r'<script\b[^>]*\bid=["\x27]seed["\x27][^>]*>(.*?)</script>',src,re.S|re.I)
assert len(seeds)==1
products=json.loads(seeds[0]); assert isinstance(products,list) and products
colors=("#17181c","#f4f3ed","#8b8d91","#414248","#ba2634","#74283e","#2456b1","#25334d","#265740","#633a82","#c3a88b","#d8a52a")
def jpeg(s):
    assert isinstance(s,str) and len(s)<=400023 and re.fullmatch(r'data:image/jpeg;base64,[A-Za-z0-9+/=]+',s)
    b=base64.b64decode(s[23:],validate=True); assert b[:2]==b'\xff\xd8' and b[-2:]==b'\xff\xd9'
    p=2
    while p+4<len(b):
        assert b[p]==255
        while b[p]==255:p+=1
        m=b[p];p+=1
        if m in (217,218):break
        n=int.from_bytes(b[p:p+2],'big');assert n>=2 and p+n<=len(b)
        if m in (192,193,194,195,197,198,199,201,202,203,205,206,207):
            h,w=struct.unpack(">HH",b[p+3:p+7]);assert 0<h<=640 and 0<w<=640
            return s
        p+=n
    raise ValueError("JPEG dimensions unavailable")
def key(p):return (p["title"],p.get("collection",p.get("collectionFolder") or p.get("brand")),p["department"])
manifest=json.loads((root/"catalog.json").read_text());assert manifest["mode"]=="browse-only"
approved={}
for p in products:
    assert p.get("protectedPreview") is True and p.get("mockType")=="protected"
    k=key(p);assert k not in approved,"Ambiguous duplicate product in export"
    expected=set(colors if p["department"]=="Apparel" else colors[:1])
    assert set(p["previews"])==expected,"Missing protected garment color"
    art=jpeg(p["art"]);previews={c:jpeg(p["previews"][c]) for c in colors if c in expected}
    approved[k]={"title":k[0],"collection":k[1],"department":k[2],"image":previews[colors[0]],"art":art,"previews":previews}
oldparts=[json.loads((root/p).read_text())["items"] for p in manifest["parts"]]
rows=[]; matched=0
for p in manifest["items"]:
    original=oldparts[p["part"]][p["index"]]; k=key(p)
    assert key(original)==k
    if k in approved:rows.append(approved[k]);matched+=1
    else:rows.append(original)
assert matched>0,"No matching existing public merchandise"
# Preserve existing catalog membership; never add unpublished products automatically.
def encode(x):return json.dumps(x,ensure_ascii=True,separators=(",",":")).encode()
generation=hashlib.sha256(encode(rows)).hexdigest()[:8]
sections=[];metas=[];batch=[]
def flush():
    if not batch:return
    path=f"catalog-parts/{generation}-{len(sections):02d}.json"
    sections.append((path,encode({"items":batch[:]})));batch.clear()
for r in rows:
    if batch and (len(batch)>=20 or len(encode({"items":batch+[r]}))>2_000_000):flush()
    metas.append({**{k:r[k] for k in ("title","collection","department")},"part":len(sections),"index":len(batch)})
    batch.append(r)
flush()
assert len(sections)<=100,"Too many sections; split publication or reduce preview size"
assert all(len(data)<25_000_000 for _,data in sections)
for path,data in sections:(root/path).write_bytes(data)
manifest["parts"]=[p for p,_ in sections];manifest["items"]=metas
(root/"catalog.json").write_bytes(encode(manifest))
print(f"Prepared {matched} protected mockup sets; {len(rows)} existing catalog entries retained. Review before publishing.")
