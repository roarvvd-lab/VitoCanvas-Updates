import sys,zipfile,json,re,hashlib
expected={'index.template.html','Start-VitoCanvas.ps1','server.js','package.json','manifest.webmanifest','icon-192.png','icon-512.png','sw.js','release.json'}
with zipfile.ZipFile(sys.argv[1]) as z:
    assert set(z.namelist())==expected and len(z.namelist())==len(expected) and z.testzip() is None
    files={n:z.read(n) for n in expected}
assert json.loads(files['release.json'])=={'version':'10.6.0','format':1}
s=files['index.template.html'].decode()
def patch(a,b):
    global s
    assert s.count(a)==1,(a[:100],s.count(a))
    s=s.replace(a,b)
patch('VitoCanvas V10.6 · VitoVision Signature Identity','VitoCanvas V10.6.1 · Signature Brand Identities')
patch('<div class="roar-head"><span class="roar-eyebrow">','<div class="roar-head"><img class="roar-official-logo" data-roar-logo alt="Little Roar Adventures official emblem" hidden><span class="roar-eyebrow">')
patch('>VitoVision brand settings</button>','>VitoVision &amp; Little Roar brand settings</button>')
patch('<p id="vvdBrandStatus" role="status" class="notice"></p>','''<p id="vvdBrandStatus" role="status" class="notice"></p><hr class="roar-settings-divider"><h3>Little Roar Adventures · official franchise logo</h3><p>Use the supplied ensemble logo with Kadyn and friends. This is independent from the VitoVision company logo and stays local to this device.</p><img id="roarBrandPreview" data-roar-logo alt="Local Little Roar Adventures logo preview" hidden><label class="field"><span>Choose Little Roar logo</span><input id="roarLogoFile" type="file" accept="image/png,image/jpeg,image/webp"></label><button type="button" id="roarSaveLogo" class="primary full">Apply Little Roar logo locally</button><button type="button" id="roarRemoveLogo" class="full">Restore Little Roar text branding</button><p id="roarBrandStatus" role="status" class="notice"></p>''')
patch("clone.querySelector('#vvdSettings')?.remove();","clone.querySelector('#vvdSettings')?.remove();for(let img of clone.querySelectorAll('[data-roar-logo]')){img.removeAttribute('src');img.hidden=true;}")
patch('</head><body>','''<style>.roar-official-logo{display:block;width:min(100%,340px);max-height:185px;object-fit:contain;margin:0 0 12px;filter:drop-shadow(0 6px 8px #0008)}.roar-official-logo[hidden],#roarBrandPreview[hidden]{display:none!important}#roarBrandPreview{display:block;max-width:100%;max-height:240px;object-fit:contain;margin:10px auto}.roar-settings-divider{border:0;border-top:1px solid #776148;margin:24px 0}#vvdSettings h3{color:#e8b777}@media(max-width:720px){.roar-official-logo{max-height:155px}}</style></head><body>''')
js=r'''<script>(function(){
if(!ownerMode||protectedStore)return;
const el=id=>document.getElementById(id),key='vitocanvas.littleroar.logo.v1',dlg=el('vvdSettings');let current='',busy=false;
function valid(s){return typeof s==='string'&&s.length<=1800000&&/^data:image\/(png|webp);base64,[A-Za-z0-9+/=]+$/.test(s)}
function apply(){for(let img of document.querySelectorAll('[data-roar-logo]')){img.hidden=!current;if(current)img.src=current;else img.removeAttribute('src')}el('roarRemoveLogo').disabled=!current}
function status(s){el('roarBrandStatus').textContent=s}
try{let saved=localStorage.getItem(key);if(valid(saved))current=saved}catch{}
apply();
new MutationObserver(apply).observe(el('roarShowroom'),{childList:true,subtree:true});
el('vvdBrandOpen').addEventListener('click',()=>{el('roarLogoFile').value='';status(current?'Official Little Roar logo loaded.':'Select the official Little Roar Adventures logo.');});
dlg.addEventListener('cancel',e=>{if(busy)e.preventDefault()});
el('roarSaveLogo').onclick=async()=>{if(busy)return;const f=el('roarLogoFile').files[0];if(!f){status('Select a logo first.');return}busy=true;el('roarSaveLogo').disabled=true;el('vvdSettingsClose').disabled=true;try{
if(!/^image\/(png|jpeg|webp)$/.test(f.type)||f.size>25*1024*1024)throw Error('Choose PNG, JPEG or WebP under 25 MB.');
const image=await createImageBitmap(f);try{const scale=Math.min(1,960/Math.max(image.width,image.height)),c=document.createElement('canvas');c.width=Math.max(1,Math.round(image.width*scale));c.height=Math.max(1,Math.round(image.height*scale));c.getContext('2d').drawImage(image,0,0,c.width,c.height);let src=c.toDataURL('image/png');if(!valid(src))src=c.toDataURL('image/webp',.96);if(!valid(src))throw Error('Display copy exceeds storage limit.');localStorage.setItem(key,src);current=src;apply();el('roarLogoFile').value='';status('Little Roar Adventures logo saved locally.');}finally{image.close()}
}catch(e){status('Logo not changed: '+e.message)}finally{busy=false;el('roarSaveLogo').disabled=false;el('vvdSettingsClose').disabled=false}};
el('roarRemoveLogo').onclick=()=>{if(busy)return;try{localStorage.removeItem(key);current='';apply();status('Little Roar text branding restored. Original image untouched.')}catch{status('Could not remove the local logo.')}};
})();</script>'''
patch('</body></html>',js+'</body></html>')
assert s.count('<script id="seed" type="application/json">__VITOCANVAS_PRIVATE_SEED__</script>')==1
files['index.template.html']=s.encode();files['release.json']=json.dumps({'version':'10.6.1','format':1}).encode();pkg=json.loads(files['package.json']);pkg['version']='10.6.1';files['package.json']=json.dumps(pkg).encode();files['sw.js']=re.sub(rb'vitocanvas-live-v[^"\']+',b'vitocanvas-live-v10.6.1',files['sw.js'],count=1)
with zipfile.ZipFile(sys.argv[2],'w',compression=zipfile.ZIP_DEFLATED) as z:
    for n in sorted(expected):z.writestr(n,files[n])
print('Dual identity package:',hashlib.sha256(open(sys.argv[2],'rb').read()).hexdigest())
