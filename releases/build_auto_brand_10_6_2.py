import sys,zipfile,json,re,hashlib
expected={'index.template.html','Start-VitoCanvas.ps1','server.js','package.json','manifest.webmanifest','icon-192.png','icon-512.png','sw.js','release.json'}
with zipfile.ZipFile(sys.argv[1]) as z:
    assert set(z.namelist())==expected and len(z.namelist())==len(expected) and z.testzip() is None
    files={n:z.read(n) for n in expected}
assert json.loads(files['release.json'])=={'version':'10.6.1','format':1}
s=files['index.template.html'].decode()
def patch(a,b):
    global s
    assert s.count(a)==1,(a[:120],s.count(a))
    s=s.replace(a,b)
patch('VitoCanvas V10.6.1 · Signature Brand Identities','VitoCanvas V10.6.2 · Automatic Brand Setup')
helper=r"""<script>
async function vcApprovedBrandCopy(kind,key){
  if(!ownerMode||protectedStore||location.hostname!=='127.0.0.1'||location.port!=='8765')return '';
  try{
    if(localStorage.getItem(key)||localStorage.getItem(key+'.skipAuto'))return '';
    const r=await fetch('/api/approved-brand/'+kind,{cache:'no-store',credentials:'same-origin'});
    if(!r.ok||r.headers.get('Content-Type')!=='image/png')return '';
    const blob=await r.blob();if(blob.size>4000000)return '';
    const bitmap=await createImageBitmap(blob);
    try{
      const scale=Math.min(1,960/Math.max(bitmap.width,bitmap.height)),canvas=document.createElement('canvas');
      canvas.width=Math.max(1,Math.round(bitmap.width*scale));canvas.height=Math.max(1,Math.round(bitmap.height*scale));
      canvas.getContext('2d').drawImage(bitmap,0,0,canvas.width,canvas.height);
      let encoded=canvas.toDataURL('image/png');
      if(encoded.length>1800000)encoded=canvas.toDataURL('image/webp',.96);
      if(encoded.length>1800000||!/^data:image\/(png|webp);base64,[A-Za-z0-9+/=]+$/.test(encoded))return '';
      return encoded;
    }finally{bitmap.close()}
  }catch{return ''}
}
</script>"""
patch("<script>(function(){\nconst el=id=>document.getElementById(id);\nconst about=",helper+"<script>(function(){\nconst el=id=>document.getElementById(id);\nconst about=")
patch("try{apply(localStorage.getItem(key)||'')}catch{apply('')}","""try{apply(localStorage.getItem(key)||'')}catch{apply('')}
if(!current)vcApprovedBrandCopy('vitovision',key).then(src=>{try{if(src&&!busy&&!current&&!localStorage.getItem(key)&&!localStorage.getItem(key+'.skipAuto')){localStorage.setItem(key,src);apply(src);status('Official VitoVision logo found on this PC and applied automatically.')}}catch{}});""")
patch("try{localStorage.removeItem(key);apply('');status('Text branding restored.","try{localStorage.setItem(key+'.skipAuto','1');localStorage.removeItem(key);apply('');status('Text branding restored.")
patch("try{let saved=localStorage.getItem(key);if(valid(saved))current=saved}catch{}\napply();","""try{let saved=localStorage.getItem(key);if(valid(saved))current=saved}catch{}
apply();
if(!current)vcApprovedBrandCopy('littleroar',key).then(src=>{try{if(src&&!busy&&!current&&!localStorage.getItem(key)&&!localStorage.getItem(key+'.skipAuto')){localStorage.setItem(key,src);current=src;apply();status('Official Little Roar logo found on this PC and applied automatically.')}}catch{}});""")
patch("try{localStorage.removeItem(key);current='';apply();status('Little Roar text branding restored.","try{localStorage.setItem(key+'.skipAuto','1');localStorage.removeItem(key);current='';apply();status('Little Roar text branding restored.")
assert s.count('<script id="seed" type="application/json">__VITOCANVAS_PRIVATE_SEED__</script>')==1
files['index.template.html']=s.encode()
s=files['Start-VitoCanvas.ps1'].decode()
ps=r'''# Exact uploaded logo fingerprints. This lookup reads only immediate PNG files
# in designated local folders, and returns only bytes matching an approved hash.
$approvedBrands = @{
    vitovision = @{length=2181299;hash='2f2958a40360b548cc1e41db19673f98cd6b6e08f4496a52721af6cc84c712fc'}
    littleroar = @{length=3095120;hash='41620a210227a9a14c965e7e97e1e27c786ca2605af1b457abdc83908ff959e2'}
}
function Get-ApprovedBrandImage([string]$kind) {
    $spec = $approvedBrands[$kind]
    if ($null -eq $spec) { return $null }
    $candidates = @($root, (Join-Path $root '_private'), 'D:\Downloads', 'D:\Downloads\T-shirt Designs')
    if ($env:USERPROFILE) { $candidates += (Join-Path $env:USERPROFILE 'Downloads') }
    foreach ($folder in ($candidates | Select-Object -Unique)) {
        try {
            $directory = Get-Item -LiteralPath $folder -Force -ErrorAction Stop
            if (-not $directory.PSIsContainer) { continue }
            $safe = $true; $parent = $directory
            while ($null -ne $parent) {
                if (($parent.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) { $safe = $false; break }
                $parent = $parent.Parent
            }
            if (-not $safe) { continue }
            foreach ($f in @(Get-ChildItem -LiteralPath $directory.FullName -File -Filter '*.png' -ErrorAction Stop)) {
                if ($f.Length -ne $spec.length -or ($f.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) { continue }
                # Validate the bytes actually returned, not just the name or timestamp.
                $data = [IO.File]::ReadAllBytes($f.FullName)
                if ($data.Length -ne $spec.length) { continue }
                $sha = [System.Security.Cryptography.SHA256]::Create()
                try { $digest = ([BitConverter]::ToString($sha.ComputeHash($data))).Replace('-','').ToLowerInvariant() }
                finally { $sha.Dispose() }
                if ($digest -eq $spec.hash) { return ,$data }
            }
        } catch { continue }
    }
    return $null
}
'''
patch('function Scan-Inventory {',ps+'function Scan-Inventory {')
patch("            elseif ($path -eq '/api/inventory') {","""            elseif ($path -match '^/api/approved-brand/(vitovision|littleroar)$') {
                $brandData = Get-ApprovedBrandImage $Matches[1]
                if ($null -eq $brandData) { Send-Text $stream 404 'Approved local logo not found' }
                else { Send-Response $stream 200 'image/png' $brandData }
            }
            elseif ($path -eq '/api/inventory') {""")
# Do not mistake these exact identity images for merchandise, even if copied into the inventory.
patch("                $script:files[$id] = @{path=$f.FullName;type=$mime[$f.Extension.ToLowerInvariant()]}","""                if ($hash -eq $approvedBrands.vitovision.hash -or $hash -eq $approvedBrands.littleroar.hash) { continue }
                $script:files[$id] = @{path=$f.FullName;type=$mime[$f.Extension.ToLowerInvariant()]}""")
files['Start-VitoCanvas.ps1']=s.encode()
files['release.json']=json.dumps({'version':'10.6.2','format':1}).encode();pkg=json.loads(files['package.json']);pkg['version']='10.6.2';files['package.json']=json.dumps(pkg).encode();files['sw.js']=re.sub(rb'vitocanvas-live-v[^"\']+',b'vitocanvas-live-v10.6.2',files['sw.js'],count=1)
with zipfile.ZipFile(sys.argv[2],'w',compression=zipfile.ZIP_DEFLATED) as z:
    for n in sorted(expected):z.writestr(n,files[n])
print('Automatic identity setup package:',hashlib.sha256(open(sys.argv[2],'rb').read()).hexdigest())
