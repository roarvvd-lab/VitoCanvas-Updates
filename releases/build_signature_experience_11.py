import sys,zipfile,json,re,hashlib
expected={'index.template.html','Start-VitoCanvas.ps1','server.js','package.json','manifest.webmanifest','icon-192.png','icon-512.png','sw.js','release.json'}
with zipfile.ZipFile(sys.argv[1]) as z:
    assert set(z.namelist())==expected and len(z.namelist())==len(expected) and z.testzip() is None
    files={n:z.read(n) for n in expected}
assert json.loads(files['release.json'])=={'version':'10.9.0','format':1}
s=files['index.template.html'].decode()
def patch(a,b):
    global s
    assert s.count(a)==1,(a[:120],s.count(a))
    s=s.replace(a,b)
patch('VitoCanvas V10.9 · Signature Showroom','VitoCanvas V11 · Signature Experience')
# Replace the single showroom price formatter, retaining the canonical price table.
s,n=re.subn(r'^function priceText\(p\)\{[^\r\n]*\}', 'function priceText(p){try{return sellable(p)?priceRange(p):""}catch{return ""}}',s,flags=re.M)
assert n==1,('showroom price formatter',n)
patch('<main class="wrap">','''<main class="wrap"><section id="signatureHub" class="sig-hub" aria-label="Private Creative Command Center" hidden><div class="sig-header"><div><div class="sig-kicker">VITOVISION &amp; DESIGNS / V11</div><h2>Creative Command Center</h2><p>Design, inspect, organize and present your creative work.</p></div><span class="sig-local">LOCAL WORKSPACE</span></div><div class="sig-metrics" aria-label="Catalog overview"><div><strong id="sigProducts">0</strong><span>Catalog products</span></div><div><strong id="sigCollections">0</strong><span>Collections</span></div><div><strong id="sigBooks">0</strong><span>Books</span></div><div><strong id="sigReview">0</strong><span>Naming review</span></div></div><details id="sigTools" open><summary>Creative studios <span>Open a tool to get started</span></summary><div class="sig-tools"><button type="button" data-sig-target="inventory" class="sig-tool"><span class="sig-num">01 / ORGANIZE</span><strong>Inventory Manager</strong><span>Manage products, prices and book samples.</span></button><button type="button" data-sig-target="advancedMockupOpen" class="sig-tool"><span class="sig-num">02 / DESIGN</span><strong>Advanced Mockup Studio</strong><span>Create product presentations from your artwork.</span></button><button type="button" data-sig-target="aiOpen" class="sig-tool"><span class="sig-num">03 / INSPECT</span><strong>Artwork Intelligence</strong><span>Check image resolution, transparency and duplicates.</span></button><button type="button" data-sig-target="promoOpen" class="sig-tool"><span class="sig-num">04 / PROMOTE</span><strong>Promotional Studio</strong><span>Compose social graphics and print flyers.</span></button><button type="button" data-sig-target="showroomOpen" class="sig-tool"><span class="sig-num">05 / PRESENT</span><strong>Signature Showroom</strong><span>Display collections in a private slideshow.</span></button><button type="button" data-sig-target="vvdBrandOpen" class="sig-tool"><span class="sig-num">06 / BRAND</span><strong>Brand Identity</strong><span>Manage VitoVision and Little Roar emblems.</span></button></div></details><div class="sig-footer"><span>Original artwork remains on your device.</span><span>Online hosting and live payments: not activated by this release.</span></div><p id="sigStatus" class="sig-status" role="status" hidden></p></section>''')
patch("clone.querySelector('#showroomLab')?.remove();","clone.querySelector('#showroomLab')?.remove();clone.querySelector('#signatureHub')?.remove();")
css='''<style>#signatureHub[hidden]{display:none!important}.sig-hub{border:1px solid #76505a;border-radius:15px;background:radial-gradient(ellipse at 4% 0%,#6c29374d,transparent 48%),linear-gradient(145deg,#35353b,#17171c 64%);padding:clamp(15px,3vw,26px);margin:0 0 16px;box-shadow:inset 0 1px 0 #fff2,0 10px 25px #0004;color:#f4f1ef}.sig-header{display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:10px}.sig-kicker{letter-spacing:.16em;font-size:10px;color:#e3b6aa}.sig-header h2{font-size:clamp(23px,3vw,36px);line-height:1.15;letter-spacing:-.035em;margin:7px 0}.sig-header p{font-size:13px;color:#d3ced0;margin:0 0 12px}.sig-local{font-size:10px;letter-spacing:.12em;color:#d4c8bc;border:1px solid #7d716e;padding:7px 9px;border-radius:5px}.sig-metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:9px;margin:14px 0 18px}.sig-metrics>div{background:#17171ba6;border:1px solid #656168;border-radius:9px;padding:12px;min-width:0}.sig-metrics strong{display:block;font-size:clamp(21px,3vw,32px);font-variant-numeric:tabular-nums;color:#f9eeea;line-height:1.15}.sig-metrics span{font-size:11px;color:#c8c4c6}.sig-hub summary{cursor:pointer;font-weight:700;color:#f6efec;padding:8px 0}.sig-hub summary span{font-size:11px;font-weight:400;color:#bcb8bc;margin-left:8px}.sig-tools{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:9px}.sig-hub button.sig-tool{display:flex;flex-direction:column;align-items:flex-start;text-align:left;gap:7px;white-space:normal;padding:15px;min-height:120px;color:#f5f1ee;background:linear-gradient(145deg,#38383f,#202024);border:1px solid #6e6267;border-radius:10px;transition:border-color .15s,transform .15s;min-width:0}.sig-tool:hover{border-color:#e54b61!important;transform:translateY(-1px)}.sig-tool strong{font-size:15px;line-height:1.25}.sig-tool span:last-child{font-size:11px;color:#d2cace;line-height:1.45}.sig-num{letter-spacing:.12em;font-size:10px;color:#ff9ba7}.sig-footer{display:flex;gap:8px 20px;flex-wrap:wrap;justify-content:space-between;border-top:1px solid #61565d;padding-top:12px;margin-top:18px;font-size:11px;color:#c1bbbe}.sig-status{color:#ffc4b8;font-size:12px}button:focus-visible,select:focus-visible,input:focus-visible,textarea:focus-visible,summary:focus-visible{outline:2px solid #ff7586;outline-offset:2px}.dialog button{min-height:34px}.dialog .field{min-width:0}.dialog .field input:not([type=checkbox]):not([type=radio]),.dialog .field select,.dialog .field textarea{max-width:100%;box-sizing:border-box}@media(max-width:760px){.sig-tools{grid-template-columns:repeat(2,minmax(0,1fr))}.sig-metrics{grid-template-columns:repeat(2,minmax(0,1fr))}.sig-hub button.sig-tool{padding:12px;min-height:115px}.sig-hub summary span{display:block;margin:3px 0 0}.dialog button{min-height:40px}}@media(max-width:380px){.sig-tools{grid-template-columns:1fr}}@media(prefers-reduced-motion:reduce){.sig-tool{transition:none!important}.sig-tool:hover{transform:none!important}}</style>'''
js=r'''<script>(function(){
const hub=document.getElementById('signatureHub');
if(!hub||!ownerMode||protectedStore)return;
const el=id=>document.getElementById(id),key='vitocanvas.signature.tools.open.v1';
hub.hidden=false;
function refresh(){
  const list=Array.isArray(products)?products:[];
  el('sigProducts').textContent=list.length;
  el('sigCollections').textContent=new Set(list.map(collectionOf).filter(Boolean)).size;
  el('sigBooks').textContent=list.filter(p=>departmentOf(p)==='Books').length;
  el('sigReview').textContent=list.filter(p=>p.needsName||genericTitle(p.title)).length;
}
try{if(localStorage.getItem(key)==='false')el('sigTools').open=false}catch{}
el('sigTools').addEventListener('toggle',()=>{try{localStorage.setItem(key,String(el('sigTools').open))}catch{}});
const allowed=new Set(['inventory','advancedMockupOpen','aiOpen','promoOpen','showroomOpen','vvdBrandOpen']);
hub.addEventListener('click',e=>{
  const button=e.target.closest('[data-sig-target]');
  if(!button||!allowed.has(button.dataset.sigTarget)||!ownerMode||protectedStore)return;
  const status=el('sigStatus');status.hidden=true;
  try{
    const owner=el('owner');
    if(document.querySelector('dialog[open]'))throw Error('Close the open studio before launching another.');
    ownerList();owner.showModal();
    if(button.dataset.sigTarget!=='inventory'){
      const target=el(button.dataset.sigTarget);
      if(!target||target.disabled)throw Error('This studio is currently unavailable.');
      target.click();
    }
  }catch(err){status.textContent=String(err.message||err);status.hidden=false}
});
refresh();
let queued=false;
const observer=new MutationObserver(()=>{if(queued)return;queued=true;requestAnimationFrame(()=>{queued=false;refresh()})});
const grid=el('grid');if(grid)observer.observe(grid,{childList:true});
const departments=el('departmentFilters');if(departments)observer.observe(departments,{childList:true});
})();</script>'''
patch('</head><body>',css+'</head><body>')
patch('</body></html>',js+'</body></html>')
assert s.count('<script id="seed" type="application/json">__VITOCANVAS_PRIVATE_SEED__</script>')==1
files['index.template.html']=s.encode();files['release.json']=json.dumps({'version':'11.0.0','format':1}).encode();pkg=json.loads(files['package.json']);pkg['version']='11.0.0';files['package.json']=json.dumps(pkg).encode();files['sw.js']=re.sub(rb'vitocanvas-live-v[^"\']+',b'vitocanvas-live-v11.0.0',files['sw.js'],count=1)
with zipfile.ZipFile(sys.argv[2],'w',compression=zipfile.ZIP_DEFLATED) as z:
    for n in sorted(expected):z.writestr(n,files[n])
print('V11 Signature Experience package:',hashlib.sha256(open(sys.argv[2],'rb').read()).hexdigest())
+(p.sale.cents/100).toFixed(2);let sizes=p.sale.sizes||[];let prices=sizes.map(s=>unitPrice(p,s)).filter(n=>Number.isFinite(n)&&n>0);if(!prices.length)return '';let a=Math.min(...prices),b=Math.max(...prices);return '
patch('<main class="wrap">','''<main class="wrap"><section id="signatureHub" class="sig-hub" aria-label="Private Creative Command Center" hidden><div class="sig-header"><div><div class="sig-kicker">VITOVISION &amp; DESIGNS / V11</div><h2>Creative Command Center</h2><p>Design, inspect, organize and present your creative work.</p></div><span class="sig-local">LOCAL WORKSPACE</span></div><div class="sig-metrics" aria-label="Catalog overview"><div><strong id="sigProducts">0</strong><span>Catalog products</span></div><div><strong id="sigCollections">0</strong><span>Collections</span></div><div><strong id="sigBooks">0</strong><span>Books</span></div><div><strong id="sigReview">0</strong><span>Naming review</span></div></div><details id="sigTools" open><summary>Creative studios <span>Open a tool to get started</span></summary><div class="sig-tools"><button type="button" data-sig-target="inventory" class="sig-tool"><span class="sig-num">01 / ORGANIZE</span><strong>Inventory Manager</strong><span>Manage products, prices and book samples.</span></button><button type="button" data-sig-target="advancedMockupOpen" class="sig-tool"><span class="sig-num">02 / DESIGN</span><strong>Advanced Mockup Studio</strong><span>Create product presentations from your artwork.</span></button><button type="button" data-sig-target="aiOpen" class="sig-tool"><span class="sig-num">03 / INSPECT</span><strong>Artwork Intelligence</strong><span>Check image resolution, transparency and duplicates.</span></button><button type="button" data-sig-target="promoOpen" class="sig-tool"><span class="sig-num">04 / PROMOTE</span><strong>Promotional Studio</strong><span>Compose social graphics and print flyers.</span></button><button type="button" data-sig-target="showroomOpen" class="sig-tool"><span class="sig-num">05 / PRESENT</span><strong>Signature Showroom</strong><span>Display collections in a private slideshow.</span></button><button type="button" data-sig-target="vvdBrandOpen" class="sig-tool"><span class="sig-num">06 / BRAND</span><strong>Brand Identity</strong><span>Manage VitoVision and Little Roar emblems.</span></button></div></details><div class="sig-footer"><span>Original artwork remains on your device.</span><span>Online hosting and live payments: not activated by this release.</span></div><p id="sigStatus" class="sig-status" role="status" hidden></p></section>''')
patch("clone.querySelector('#showroomLab')?.remove();","clone.querySelector('#showroomLab')?.remove();clone.querySelector('#signatureHub')?.remove();")
css='''<style>#signatureHub[hidden]{display:none!important}.sig-hub{border:1px solid #76505a;border-radius:15px;background:radial-gradient(ellipse at 4% 0%,#6c29374d,transparent 48%),linear-gradient(145deg,#35353b,#17171c 64%);padding:clamp(15px,3vw,26px);margin:0 0 16px;box-shadow:inset 0 1px 0 #fff2,0 10px 25px #0004;color:#f4f1ef}.sig-header{display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:10px}.sig-kicker{letter-spacing:.16em;font-size:10px;color:#e3b6aa}.sig-header h2{font-size:clamp(23px,3vw,36px);line-height:1.15;letter-spacing:-.035em;margin:7px 0}.sig-header p{font-size:13px;color:#d3ced0;margin:0 0 12px}.sig-local{font-size:10px;letter-spacing:.12em;color:#d4c8bc;border:1px solid #7d716e;padding:7px 9px;border-radius:5px}.sig-metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:9px;margin:14px 0 18px}.sig-metrics>div{background:#17171ba6;border:1px solid #656168;border-radius:9px;padding:12px;min-width:0}.sig-metrics strong{display:block;font-size:clamp(21px,3vw,32px);font-variant-numeric:tabular-nums;color:#f9eeea;line-height:1.15}.sig-metrics span{font-size:11px;color:#c8c4c6}.sig-hub summary{cursor:pointer;font-weight:700;color:#f6efec;padding:8px 0}.sig-hub summary span{font-size:11px;font-weight:400;color:#bcb8bc;margin-left:8px}.sig-tools{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:9px}.sig-hub button.sig-tool{display:flex;flex-direction:column;align-items:flex-start;text-align:left;gap:7px;white-space:normal;padding:15px;min-height:120px;color:#f5f1ee;background:linear-gradient(145deg,#38383f,#202024);border:1px solid #6e6267;border-radius:10px;transition:border-color .15s,transform .15s;min-width:0}.sig-tool:hover{border-color:#e54b61!important;transform:translateY(-1px)}.sig-tool strong{font-size:15px;line-height:1.25}.sig-tool span:last-child{font-size:11px;color:#d2cace;line-height:1.45}.sig-num{letter-spacing:.12em;font-size:10px;color:#ff9ba7}.sig-footer{display:flex;gap:8px 20px;flex-wrap:wrap;justify-content:space-between;border-top:1px solid #61565d;padding-top:12px;margin-top:18px;font-size:11px;color:#c1bbbe}.sig-status{color:#ffc4b8;font-size:12px}button:focus-visible,select:focus-visible,input:focus-visible,textarea:focus-visible,summary:focus-visible{outline:2px solid #ff7586;outline-offset:2px}.dialog button{min-height:34px}.dialog .field{min-width:0}.dialog .field input:not([type=checkbox]):not([type=radio]),.dialog .field select,.dialog .field textarea{max-width:100%;box-sizing:border-box}@media(max-width:760px){.sig-tools{grid-template-columns:repeat(2,minmax(0,1fr))}.sig-metrics{grid-template-columns:repeat(2,minmax(0,1fr))}.sig-hub button.sig-tool{padding:12px;min-height:115px}.sig-hub summary span{display:block;margin:3px 0 0}.dialog button{min-height:40px}}@media(max-width:380px){.sig-tools{grid-template-columns:1fr}}@media(prefers-reduced-motion:reduce){.sig-tool{transition:none!important}.sig-tool:hover{transform:none!important}}</style>'''
js=r'''<script>(function(){
const hub=document.getElementById('signatureHub');
if(!hub||!ownerMode||protectedStore)return;
const el=id=>document.getElementById(id),key='vitocanvas.signature.tools.open.v1';
hub.hidden=false;
function refresh(){
  const list=Array.isArray(products)?products:[];
  el('sigProducts').textContent=list.length;
  el('sigCollections').textContent=new Set(list.map(collectionOf).filter(Boolean)).size;
  el('sigBooks').textContent=list.filter(p=>departmentOf(p)==='Books').length;
  el('sigReview').textContent=list.filter(p=>p.needsName||genericTitle(p.title)).length;
}
try{if(localStorage.getItem(key)==='false')el('sigTools').open=false}catch{}
el('sigTools').addEventListener('toggle',()=>{try{localStorage.setItem(key,String(el('sigTools').open))}catch{}});
const allowed=new Set(['inventory','advancedMockupOpen','aiOpen','promoOpen','showroomOpen','vvdBrandOpen']);
hub.addEventListener('click',e=>{
  const button=e.target.closest('[data-sig-target]');
  if(!button||!allowed.has(button.dataset.sigTarget)||!ownerMode||protectedStore)return;
  const status=el('sigStatus');status.hidden=true;
  try{
    const owner=el('owner');
    if(document.querySelector('dialog[open]'))throw Error('Close the open studio before launching another.');
    ownerList();owner.showModal();
    if(button.dataset.sigTarget!=='inventory'){
      const target=el(button.dataset.sigTarget);
      if(!target||target.disabled)throw Error('This studio is currently unavailable.');
      target.click();
    }
  }catch(err){status.textContent=String(err.message||err);status.hidden=false}
});
refresh();
let queued=false;
const observer=new MutationObserver(()=>{if(queued)return;queued=true;requestAnimationFrame(()=>{queued=false;refresh()})});
const grid=el('grid');if(grid)observer.observe(grid,{childList:true});
const departments=el('departmentFilters');if(departments)observer.observe(departments,{childList:true});
})();</script>'''
patch('</head><body>',css+'</head><body>')
patch('</body></html>',js+'</body></html>')
assert s.count('<script id="seed" type="application/json">__VITOCANVAS_PRIVATE_SEED__</script>')==1
files['index.template.html']=s.encode();files['release.json']=json.dumps({'version':'11.0.0','format':1}).encode();pkg=json.loads(files['package.json']);pkg['version']='11.0.0';files['package.json']=json.dumps(pkg).encode();files['sw.js']=re.sub(rb'vitocanvas-live-v[^"\']+',b'vitocanvas-live-v11.0.0',files['sw.js'],count=1)
with zipfile.ZipFile(sys.argv[2],'w',compression=zipfile.ZIP_DEFLATED) as z:
    for n in sorted(expected):z.writestr(n,files[n])
print('V11 Signature Experience package:',hashlib.sha256(open(sys.argv[2],'rb').read()).hexdigest())
+a.toFixed(2)+(a!==b?' – 
patch('<main class="wrap">','''<main class="wrap"><section id="signatureHub" class="sig-hub" aria-label="Private Creative Command Center" hidden><div class="sig-header"><div><div class="sig-kicker">VITOVISION &amp; DESIGNS / V11</div><h2>Creative Command Center</h2><p>Design, inspect, organize and present your creative work.</p></div><span class="sig-local">LOCAL WORKSPACE</span></div><div class="sig-metrics" aria-label="Catalog overview"><div><strong id="sigProducts">0</strong><span>Catalog products</span></div><div><strong id="sigCollections">0</strong><span>Collections</span></div><div><strong id="sigBooks">0</strong><span>Books</span></div><div><strong id="sigReview">0</strong><span>Naming review</span></div></div><details id="sigTools" open><summary>Creative studios <span>Open a tool to get started</span></summary><div class="sig-tools"><button type="button" data-sig-target="inventory" class="sig-tool"><span class="sig-num">01 / ORGANIZE</span><strong>Inventory Manager</strong><span>Manage products, prices and book samples.</span></button><button type="button" data-sig-target="advancedMockupOpen" class="sig-tool"><span class="sig-num">02 / DESIGN</span><strong>Advanced Mockup Studio</strong><span>Create product presentations from your artwork.</span></button><button type="button" data-sig-target="aiOpen" class="sig-tool"><span class="sig-num">03 / INSPECT</span><strong>Artwork Intelligence</strong><span>Check image resolution, transparency and duplicates.</span></button><button type="button" data-sig-target="promoOpen" class="sig-tool"><span class="sig-num">04 / PROMOTE</span><strong>Promotional Studio</strong><span>Compose social graphics and print flyers.</span></button><button type="button" data-sig-target="showroomOpen" class="sig-tool"><span class="sig-num">05 / PRESENT</span><strong>Signature Showroom</strong><span>Display collections in a private slideshow.</span></button><button type="button" data-sig-target="vvdBrandOpen" class="sig-tool"><span class="sig-num">06 / BRAND</span><strong>Brand Identity</strong><span>Manage VitoVision and Little Roar emblems.</span></button></div></details><div class="sig-footer"><span>Original artwork remains on your device.</span><span>Online hosting and live payments: not activated by this release.</span></div><p id="sigStatus" class="sig-status" role="status" hidden></p></section>''')
patch("clone.querySelector('#showroomLab')?.remove();","clone.querySelector('#showroomLab')?.remove();clone.querySelector('#signatureHub')?.remove();")
css='''<style>#signatureHub[hidden]{display:none!important}.sig-hub{border:1px solid #76505a;border-radius:15px;background:radial-gradient(ellipse at 4% 0%,#6c29374d,transparent 48%),linear-gradient(145deg,#35353b,#17171c 64%);padding:clamp(15px,3vw,26px);margin:0 0 16px;box-shadow:inset 0 1px 0 #fff2,0 10px 25px #0004;color:#f4f1ef}.sig-header{display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:10px}.sig-kicker{letter-spacing:.16em;font-size:10px;color:#e3b6aa}.sig-header h2{font-size:clamp(23px,3vw,36px);line-height:1.15;letter-spacing:-.035em;margin:7px 0}.sig-header p{font-size:13px;color:#d3ced0;margin:0 0 12px}.sig-local{font-size:10px;letter-spacing:.12em;color:#d4c8bc;border:1px solid #7d716e;padding:7px 9px;border-radius:5px}.sig-metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:9px;margin:14px 0 18px}.sig-metrics>div{background:#17171ba6;border:1px solid #656168;border-radius:9px;padding:12px;min-width:0}.sig-metrics strong{display:block;font-size:clamp(21px,3vw,32px);font-variant-numeric:tabular-nums;color:#f9eeea;line-height:1.15}.sig-metrics span{font-size:11px;color:#c8c4c6}.sig-hub summary{cursor:pointer;font-weight:700;color:#f6efec;padding:8px 0}.sig-hub summary span{font-size:11px;font-weight:400;color:#bcb8bc;margin-left:8px}.sig-tools{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:9px}.sig-hub button.sig-tool{display:flex;flex-direction:column;align-items:flex-start;text-align:left;gap:7px;white-space:normal;padding:15px;min-height:120px;color:#f5f1ee;background:linear-gradient(145deg,#38383f,#202024);border:1px solid #6e6267;border-radius:10px;transition:border-color .15s,transform .15s;min-width:0}.sig-tool:hover{border-color:#e54b61!important;transform:translateY(-1px)}.sig-tool strong{font-size:15px;line-height:1.25}.sig-tool span:last-child{font-size:11px;color:#d2cace;line-height:1.45}.sig-num{letter-spacing:.12em;font-size:10px;color:#ff9ba7}.sig-footer{display:flex;gap:8px 20px;flex-wrap:wrap;justify-content:space-between;border-top:1px solid #61565d;padding-top:12px;margin-top:18px;font-size:11px;color:#c1bbbe}.sig-status{color:#ffc4b8;font-size:12px}button:focus-visible,select:focus-visible,input:focus-visible,textarea:focus-visible,summary:focus-visible{outline:2px solid #ff7586;outline-offset:2px}.dialog button{min-height:34px}.dialog .field{min-width:0}.dialog .field input:not([type=checkbox]):not([type=radio]),.dialog .field select,.dialog .field textarea{max-width:100%;box-sizing:border-box}@media(max-width:760px){.sig-tools{grid-template-columns:repeat(2,minmax(0,1fr))}.sig-metrics{grid-template-columns:repeat(2,minmax(0,1fr))}.sig-hub button.sig-tool{padding:12px;min-height:115px}.sig-hub summary span{display:block;margin:3px 0 0}.dialog button{min-height:40px}}@media(max-width:380px){.sig-tools{grid-template-columns:1fr}}@media(prefers-reduced-motion:reduce){.sig-tool{transition:none!important}.sig-tool:hover{transform:none!important}}</style>'''
js=r'''<script>(function(){
const hub=document.getElementById('signatureHub');
if(!hub||!ownerMode||protectedStore)return;
const el=id=>document.getElementById(id),key='vitocanvas.signature.tools.open.v1';
hub.hidden=false;
function refresh(){
  const list=Array.isArray(products)?products:[];
  el('sigProducts').textContent=list.length;
  el('sigCollections').textContent=new Set(list.map(collectionOf).filter(Boolean)).size;
  el('sigBooks').textContent=list.filter(p=>departmentOf(p)==='Books').length;
  el('sigReview').textContent=list.filter(p=>p.needsName||genericTitle(p.title)).length;
}
try{if(localStorage.getItem(key)==='false')el('sigTools').open=false}catch{}
el('sigTools').addEventListener('toggle',()=>{try{localStorage.setItem(key,String(el('sigTools').open))}catch{}});
const allowed=new Set(['inventory','advancedMockupOpen','aiOpen','promoOpen','showroomOpen','vvdBrandOpen']);
hub.addEventListener('click',e=>{
  const button=e.target.closest('[data-sig-target]');
  if(!button||!allowed.has(button.dataset.sigTarget)||!ownerMode||protectedStore)return;
  const status=el('sigStatus');status.hidden=true;
  try{
    const owner=el('owner');
    if(document.querySelector('dialog[open]'))throw Error('Close the open studio before launching another.');
    ownerList();owner.showModal();
    if(button.dataset.sigTarget!=='inventory'){
      const target=el(button.dataset.sigTarget);
      if(!target||target.disabled)throw Error('This studio is currently unavailable.');
      target.click();
    }
  }catch(err){status.textContent=String(err.message||err);status.hidden=false}
});
refresh();
let queued=false;
const observer=new MutationObserver(()=>{if(queued)return;queued=true;requestAnimationFrame(()=>{queued=false;refresh()})});
const grid=el('grid');if(grid)observer.observe(grid,{childList:true});
const departments=el('departmentFilters');if(departments)observer.observe(departments,{childList:true});
})();</script>'''
patch('</head><body>',css+'</head><body>')
patch('</body></html>',js+'</body></html>')
assert s.count('<script id="seed" type="application/json">__VITOCANVAS_PRIVATE_SEED__</script>')==1
files['index.template.html']=s.encode();files['release.json']=json.dumps({'version':'11.0.0','format':1}).encode();pkg=json.loads(files['package.json']);pkg['version']='11.0.0';files['package.json']=json.dumps(pkg).encode();files['sw.js']=re.sub(rb'vitocanvas-live-v[^"\']+',b'vitocanvas-live-v11.0.0',files['sw.js'],count=1)
with zipfile.ZipFile(sys.argv[2],'w',compression=zipfile.ZIP_DEFLATED) as z:
    for n in sorted(expected):z.writestr(n,files[n])
print('V11 Signature Experience package:',hashlib.sha256(open(sys.argv[2],'rb').read()).hexdigest())
+b.toFixed(2):'')}catch{return ''}}","function priceText(p){try{return sellable(p)?priceRange(p):''}catch{return ''}}")
patch('<main class="wrap">','''<main class="wrap"><section id="signatureHub" class="sig-hub" aria-label="Private Creative Command Center" hidden><div class="sig-header"><div><div class="sig-kicker">VITOVISION &amp; DESIGNS / V11</div><h2>Creative Command Center</h2><p>Design, inspect, organize and present your creative work.</p></div><span class="sig-local">LOCAL WORKSPACE</span></div><div class="sig-metrics" aria-label="Catalog overview"><div><strong id="sigProducts">0</strong><span>Catalog products</span></div><div><strong id="sigCollections">0</strong><span>Collections</span></div><div><strong id="sigBooks">0</strong><span>Books</span></div><div><strong id="sigReview">0</strong><span>Naming review</span></div></div><details id="sigTools" open><summary>Creative studios <span>Open a tool to get started</span></summary><div class="sig-tools"><button type="button" data-sig-target="inventory" class="sig-tool"><span class="sig-num">01 / ORGANIZE</span><strong>Inventory Manager</strong><span>Manage products, prices and book samples.</span></button><button type="button" data-sig-target="advancedMockupOpen" class="sig-tool"><span class="sig-num">02 / DESIGN</span><strong>Advanced Mockup Studio</strong><span>Create product presentations from your artwork.</span></button><button type="button" data-sig-target="aiOpen" class="sig-tool"><span class="sig-num">03 / INSPECT</span><strong>Artwork Intelligence</strong><span>Check image resolution, transparency and duplicates.</span></button><button type="button" data-sig-target="promoOpen" class="sig-tool"><span class="sig-num">04 / PROMOTE</span><strong>Promotional Studio</strong><span>Compose social graphics and print flyers.</span></button><button type="button" data-sig-target="showroomOpen" class="sig-tool"><span class="sig-num">05 / PRESENT</span><strong>Signature Showroom</strong><span>Display collections in a private slideshow.</span></button><button type="button" data-sig-target="vvdBrandOpen" class="sig-tool"><span class="sig-num">06 / BRAND</span><strong>Brand Identity</strong><span>Manage VitoVision and Little Roar emblems.</span></button></div></details><div class="sig-footer"><span>Original artwork remains on your device.</span><span>Online hosting and live payments: not activated by this release.</span></div><p id="sigStatus" class="sig-status" role="status" hidden></p></section>''')
patch("clone.querySelector('#showroomLab')?.remove();","clone.querySelector('#showroomLab')?.remove();clone.querySelector('#signatureHub')?.remove();")
css='''<style>#signatureHub[hidden]{display:none!important}.sig-hub{border:1px solid #76505a;border-radius:15px;background:radial-gradient(ellipse at 4% 0%,#6c29374d,transparent 48%),linear-gradient(145deg,#35353b,#17171c 64%);padding:clamp(15px,3vw,26px);margin:0 0 16px;box-shadow:inset 0 1px 0 #fff2,0 10px 25px #0004;color:#f4f1ef}.sig-header{display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:10px}.sig-kicker{letter-spacing:.16em;font-size:10px;color:#e3b6aa}.sig-header h2{font-size:clamp(23px,3vw,36px);line-height:1.15;letter-spacing:-.035em;margin:7px 0}.sig-header p{font-size:13px;color:#d3ced0;margin:0 0 12px}.sig-local{font-size:10px;letter-spacing:.12em;color:#d4c8bc;border:1px solid #7d716e;padding:7px 9px;border-radius:5px}.sig-metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:9px;margin:14px 0 18px}.sig-metrics>div{background:#17171ba6;border:1px solid #656168;border-radius:9px;padding:12px;min-width:0}.sig-metrics strong{display:block;font-size:clamp(21px,3vw,32px);font-variant-numeric:tabular-nums;color:#f9eeea;line-height:1.15}.sig-metrics span{font-size:11px;color:#c8c4c6}.sig-hub summary{cursor:pointer;font-weight:700;color:#f6efec;padding:8px 0}.sig-hub summary span{font-size:11px;font-weight:400;color:#bcb8bc;margin-left:8px}.sig-tools{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:9px}.sig-hub button.sig-tool{display:flex;flex-direction:column;align-items:flex-start;text-align:left;gap:7px;white-space:normal;padding:15px;min-height:120px;color:#f5f1ee;background:linear-gradient(145deg,#38383f,#202024);border:1px solid #6e6267;border-radius:10px;transition:border-color .15s,transform .15s;min-width:0}.sig-tool:hover{border-color:#e54b61!important;transform:translateY(-1px)}.sig-tool strong{font-size:15px;line-height:1.25}.sig-tool span:last-child{font-size:11px;color:#d2cace;line-height:1.45}.sig-num{letter-spacing:.12em;font-size:10px;color:#ff9ba7}.sig-footer{display:flex;gap:8px 20px;flex-wrap:wrap;justify-content:space-between;border-top:1px solid #61565d;padding-top:12px;margin-top:18px;font-size:11px;color:#c1bbbe}.sig-status{color:#ffc4b8;font-size:12px}button:focus-visible,select:focus-visible,input:focus-visible,textarea:focus-visible,summary:focus-visible{outline:2px solid #ff7586;outline-offset:2px}.dialog button{min-height:34px}.dialog .field{min-width:0}.dialog .field input:not([type=checkbox]):not([type=radio]),.dialog .field select,.dialog .field textarea{max-width:100%;box-sizing:border-box}@media(max-width:760px){.sig-tools{grid-template-columns:repeat(2,minmax(0,1fr))}.sig-metrics{grid-template-columns:repeat(2,minmax(0,1fr))}.sig-hub button.sig-tool{padding:12px;min-height:115px}.sig-hub summary span{display:block;margin:3px 0 0}.dialog button{min-height:40px}}@media(max-width:380px){.sig-tools{grid-template-columns:1fr}}@media(prefers-reduced-motion:reduce){.sig-tool{transition:none!important}.sig-tool:hover{transform:none!important}}</style>'''
js=r'''<script>(function(){
const hub=document.getElementById('signatureHub');
if(!hub||!ownerMode||protectedStore)return;
const el=id=>document.getElementById(id),key='vitocanvas.signature.tools.open.v1';
hub.hidden=false;
function refresh(){
  const list=Array.isArray(products)?products:[];
  el('sigProducts').textContent=list.length;
  el('sigCollections').textContent=new Set(list.map(collectionOf).filter(Boolean)).size;
  el('sigBooks').textContent=list.filter(p=>departmentOf(p)==='Books').length;
  el('sigReview').textContent=list.filter(p=>p.needsName||genericTitle(p.title)).length;
}
try{if(localStorage.getItem(key)==='false')el('sigTools').open=false}catch{}
el('sigTools').addEventListener('toggle',()=>{try{localStorage.setItem(key,String(el('sigTools').open))}catch{}});
const allowed=new Set(['inventory','advancedMockupOpen','aiOpen','promoOpen','showroomOpen','vvdBrandOpen']);
hub.addEventListener('click',e=>{
  const button=e.target.closest('[data-sig-target]');
  if(!button||!allowed.has(button.dataset.sigTarget)||!ownerMode||protectedStore)return;
  const status=el('sigStatus');status.hidden=true;
  try{
    const owner=el('owner');
    if(document.querySelector('dialog[open]'))throw Error('Close the open studio before launching another.');
    ownerList();owner.showModal();
    if(button.dataset.sigTarget!=='inventory'){
      const target=el(button.dataset.sigTarget);
      if(!target||target.disabled)throw Error('This studio is currently unavailable.');
      target.click();
    }
  }catch(err){status.textContent=String(err.message||err);status.hidden=false}
});
refresh();
let queued=false;
const observer=new MutationObserver(()=>{if(queued)return;queued=true;requestAnimationFrame(()=>{queued=false;refresh()})});
const grid=el('grid');if(grid)observer.observe(grid,{childList:true});
const departments=el('departmentFilters');if(departments)observer.observe(departments,{childList:true});
})();</script>'''
patch('</head><body>',css+'</head><body>')
patch('</body></html>',js+'</body></html>')
assert s.count('<script id="seed" type="application/json">__VITOCANVAS_PRIVATE_SEED__</script>')==1
files['index.template.html']=s.encode();files['release.json']=json.dumps({'version':'11.0.0','format':1}).encode();pkg=json.loads(files['package.json']);pkg['version']='11.0.0';files['package.json']=json.dumps(pkg).encode();files['sw.js']=re.sub(rb'vitocanvas-live-v[^"\']+',b'vitocanvas-live-v11.0.0',files['sw.js'],count=1)
with zipfile.ZipFile(sys.argv[2],'w',compression=zipfile.ZIP_DEFLATED) as z:
    for n in sorted(expected):z.writestr(n,files[n])
print('V11 Signature Experience package:',hashlib.sha256(open(sys.argv[2],'rb').read()).hexdigest())
