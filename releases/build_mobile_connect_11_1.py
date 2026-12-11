import sys,zipfile,json,re,hashlib
expected={'index.template.html','Start-VitoCanvas.ps1','server.js','package.json','manifest.webmanifest','icon-192.png','icon-512.png','sw.js','release.json'}
with zipfile.ZipFile(sys.argv[1]) as z:
    assert set(z.namelist())==expected and len(z.namelist())==len(expected) and z.testzip() is None
    files={n:z.read(n) for n in expected}
assert json.loads(files['release.json'])=={'version':'11.0.0','format':1}
s=files['index.template.html'].decode()
def patch(a,b):
    global s
    assert s.count(a)==1,(a[:120],s.count(a))
    s=s.replace(a,b)
patch('VitoCanvas V11 · Signature Experience','VitoCanvas V11.1 · Mobile Connect')
patch('<button type="button" id="showroomOpen"','<button type="button" id="mobileOpen" class="primary full">Mobile Connect</button><button type="button" id="showroomOpen"')
patch('<button type="button" data-sig-target="vvdBrandOpen"','<button type="button" data-sig-target="mobileOpen" class="sig-tool"><span class="sig-num">07 / CONNECT</span><strong>Mobile Connect</strong><span>Private Wi-Fi showroom and QR access.</span></button><button type="button" data-sig-target="vvdBrandOpen"')
patch("'showroomOpen','vvdBrandOpen']);","'showroomOpen','vvdBrandOpen','mobileOpen']);")
patch("clone.querySelector('#signatureHub')?.remove();","clone.querySelector('#signatureHub')?.remove();clone.querySelector('#mobileLab')?.remove();clone.querySelector('#mobileOpen')?.remove();")
patch("||document.getElementById('showroomLab')?.open||","||document.getElementById('showroomLab')?.open||document.getElementById('mobileLab')?.open||")
markup='''<dialog id="mobileLab" class="dialog"><div class="modalhead"><div class="vc-modal-brand"><span class="vc-overline">OWNER / PRIVATE MOBILE ACCESS</span><h2>Mobile Connect</h2></div><button id="mobClose" type="button" aria-label="Close">✕</button></div><div class="modalbody"><p>Share a read-only, watermarked showroom snapshot with a phone on trusted private Wi-Fi. Keep VitoCanvas running on your PC.</p><label class="field"><span>Private network interface</span><select id="mobNetwork"></select></label><label class="field"><span>Collection to share</span><select id="mobCollection"></select></label><label class="field"><span>Session duration</span><select id="mobMinutes"><option value="30">30 minutes</option><option value="60" selected>1 hour</option><option value="120">2 hours</option></select></label><label><input type="checkbox" id="mobPrices"> Include catalog prices</label><p class="small">Only named, eligible products outside private folders are included, up to 500 items. Books show covers only. Images are reduced to 640 pixels and watermarked. Original files are not shared. Start a new session to refresh the snapshot.</p><p class="small">The QR contains a secret access link. Local HTTP is not encrypted: use trusted Wi-Fi, keep the link private, and never forward ports. Windows may request private-network firewall permission. Screenshots cannot be prevented.</p><div class="mob-actions"><button id="mobStart" type="button" class="primary" disabled>Start private mobile session</button><button id="mobStop" type="button">Stop sharing</button><button id="mobRefresh" type="button">Refresh connection</button></div><p id="mobStatus" role="status" class="notice">Checking private network…</p><div id="mobResult" hidden><canvas id="mobQR" aria-label="Private mobile access QR code"></canvas><p>Scan with your phone camera on the same Wi-Fi.</p><input id="mobLink" readonly aria-label="Private mobile address"><button id="mobCopy" type="button">Copy private link</button><p id="mobExpiry" class="small"></p></div></div></dialog>'''
css='''<style>#mobileLab{max-width:min(690px,96vw)}#mobileLab [hidden]{display:none!important}.mob-actions{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}#mobResult{text-align:center;padding:16px;border:1px solid #735057;border-radius:12px;background:#24242a}#mobQR{display:block;width:min(100%,310px);height:auto;margin:auto;border:8px solid white}#mobLink{width:100%;font-size:12px;box-sizing:border-box;margin-bottom:8px}#mobStatus{overflow-wrap:anywhere}</style>'''
js=r'''<script>(function(){
if(!ownerMode||protectedStore)return;
const el=id=>document.getElementById(id),dlg=el('mobileLab');let busy=false;
const status=t=>el('mobStatus').textContent=t;
function local(){return location.protocol==='http:'&&location.hostname==='127.0.0.1'&&location.port==='8765'}
async function api(action,data){if(!local())throw Error('Open the Windows desktop shortcut to use Mobile Connect.');let opts={cache:'no-store',signal:AbortSignal.timeout(30000)};if(data!==undefined){opts.method='POST';opts.headers={'Content-Type':'application/json','X-VitoCanvas-Mobile':'1'};opts.body=JSON.stringify(data).replace(/[^\x00-\x7F]/g,c=>'\\u'+c.charCodeAt(0).toString(16).padStart(4,'0'))}let r=await fetch('/api/mobile/'+action,opts),v=await r.json();if(!r.ok||v.ok===false)throw Error(v.message||'Mobile service unavailable');return v}
function clearLink(){el('mobResult').hidden=true;el('mobLink').value='';let c=el('mobQR');c.getContext('2d').clearRect(0,0,c.width,c.height)}
function showLink(v){clearLink();if(!v.active)return;let u=new URL(v.url);if(u.protocol!=='http:'||u.port!=='8766'||!/^\/[a-f0-9]{48}\/$/.test(u.pathname))throw Error('Invalid private link');let qr=new ClosetQR(-1,ClosetQRLevel.M);qr.addData(u.href);qr.make();let n=qr.getModuleCount(),z=8,c=el('mobQR');c.width=c.height=(n+8)*z;let x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);x.fillStyle='#000';for(let r=0;r<n;r++)for(let k=0;k<n;k++)if(qr.isDark(r,k))x.fillRect((k+4)*z,(r+4)*z,z,z);el('mobLink').value=u.href;el('mobExpiry').textContent='Shared '+v.count+' products · expires '+new Date(v.expires).toLocaleTimeString();el('mobResult').hidden=false}
function setBusy(v){busy=v;for(let id of ['mobClose','mobStart','mobStop','mobRefresh','mobNetwork','mobCollection','mobMinutes','mobPrices'])el(id).disabled=v;el('mobStart').disabled=v||!el('mobNetwork').value}
async function refresh(){try{let v=await api('status'),s=el('mobNetwork'),old=s.value;s.replaceChildren();for(let x of v.networks||[])s.add(new Option(x.name+' · '+x.ip,x.ip));if([...s.options].some(o=>o.value===old))s.value=old;showLink(v);status(v.active?'Mobile session active. Scan the QR on your phone.':s.options.length?'Ready to share.':'No eligible private IPv4 network found. Connect to trusted Wi-Fi and check the Windows network profile.')}catch(e){clearLink();el('mobNetwork').replaceChildren();status(e.message)}finally{setBusy(false)}}
el('mobileOpen').onclick=()=>{if(!ownerMode)return;let s=el('mobCollection');s.replaceChildren(new Option('All eligible collections','*'));for(let c of [...new Set(products.map(collectionOf).filter(Boolean))].sort())s.add(new Option(c,c));$('owner').close();dlg.showModal();setBusy(true);refresh()};
el('mobClose').onclick=()=>{if(!busy)dlg.close()};dlg.addEventListener('cancel',e=>{if(busy)e.preventDefault()});dlg.addEventListener('close',()=>{clearLink();$('owner').showModal()});
el('mobRefresh').onclick=()=>{if(!busy){setBusy(true);refresh()}};
el('mobNetwork').onchange=()=>setBusy(false);
el('mobCopy').onclick=async()=>{try{await navigator.clipboard.writeText(el('mobLink').value);status('Private link copied. Keep it private.')}catch{el('mobLink').select();status('Select and copy the link manually.')}};
el('mobStop').onclick=async()=>{if(busy)return;setBusy(true);try{await api('stop',{});clearLink();status('Sharing stopped. Previous link invalidated.')}catch(e){status(e.message)}finally{setBusy(false)}};
el('mobStart').onclick=async()=>{if(busy||!local())return;let selection=el('mobCollection').value,list=products.filter(p=>publicEligible(p)&&!privateInventoryPath(p)&&!p.needsName&&!genericTitle(p.title)&&(selection==='*'||collectionOf(p)===selection));if(!list.length||list.length>500){status('Select a collection with 1–500 eligible named products.');return}setBusy(true);clearLink();try{await api('begin',{ip:el('mobNetwork').value,minutes:Number(el('mobMinutes').value),count:list.length});let added=0,skipped=0;for(let p of list){status('Preparing protected preview '+(added+skipped+1)+' of '+list.length+'…');let preview;try{let src=p.mockType==='finished'&&imgsrc(p.finished)?p.finished:p.art;let img=await previewImage(src),v=previewCanvas(640);containPreview(v.ctx,img,28,28,584,584);preview=finishPreview(v.c,v.ctx,640)}catch{skipped++;continue}let price='';if(el('mobPrices').checked&&sellable(p))price=String(priceRange(p)).slice(0,80);await api('add',{title:String(p.title||'Untitled').slice(0,160),collection:String(collectionOf(p)||'').slice(0,120),department:String(departmentOf(p)||'').slice(0,60),price,image:preview});added++}if(!added)throw Error('No previews could be prepared.');let v=await api('commit',{});showLink(v);status('Sharing '+added+' protected previews'+(skipped?' · '+skipped+' unavailable images skipped':'')+'. Scan the QR on your phone.')}catch(e){try{await api('stop',{})}catch{}clearLink();status('Mobile session not started: '+e.message)}finally{setBusy(false)}};
})();</script>'''
patch('</head><body>',css+'</head><body>')
patch('</body></html>',markup+js+'</body></html>')
assert s.count('<script id="seed" type="application/json">__VITOCANVAS_PRIVATE_SEED__</script>')==1
files['index.template.html']=s.encode()
s=files['Start-VitoCanvas.ps1'].decode()
mobile_html=r'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>VitoCanvas | Private Showroom</title><style>:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#17171d;color:#f6f2ef;font:15px system-ui,sans-serif}header{padding:24px 18px;background:linear-gradient(135deg,#4d2932,#1a1a20);border-bottom:1px solid #974654}header small{letter-spacing:.16em;color:#eab8ba}h1{font-size:27px;margin:8px 0}main{max-width:1100px;margin:auto;padding:16px}.controls{display:flex;flex-wrap:wrap;gap:8px}input,select,button{font:inherit;color:inherit;background:#28282f;border:1px solid #6b6268;border-radius:8px;padding:10px;min-width:0}input,select{flex:1;min-width:140px}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:16px 0}.tile{min-width:0;border:1px solid #5c535a;background:#23232a;border-radius:10px;overflow:hidden}.tile img{width:100%;aspect-ratio:1;object-fit:contain;display:block;background:#35353d}.tile div{padding:10px}.tile strong,.tile small{display:block;overflow-wrap:anywhere}.tile small{color:#c4bbc1;margin:5px 0}.price{color:#f0b1ba;font-weight:700}.pages{display:flex;align-items:center;justify-content:space-between;gap:8px}.note{font-size:12px;color:#bfb9bf}@media(min-width:700px){.grid{grid-template-columns:repeat(4,minmax(0,1fr))}}</style></head><body><header><small>VITOVISION &amp; DESIGNS</small><h1>VitoCanvas · Private Showroom</h1><div>Creative collections on your local Wi-Fi</div></header><main><div class="controls"><input id="search" type="search" placeholder="Search merchandise" aria-label="Search merchandise"><select id="collection" aria-label="Collection"><option value="">All collections</option></select></div><p id="status" role="status">Connecting…</p><section id="grid" class="grid" aria-label="Merchandise"></section><div class="pages"><button id="prev" disabled>Previous</button><span id="page"></span><button id="next" disabled>Next</button></div><p class="note">Watermarked previews only. No checkout or editing. Keep the access link private.</p></main><script>(function(){const el=id=>document.getElementById(id),base=location.pathname;let rows=[],page=0;function render(){let q=el('search').value.trim().toLowerCase(),c=el('collection').value,list=rows.filter(r=>(!c||r.collection===c)&&(!q||(r.title+' '+r.collection+' '+r.department).toLowerCase().includes(q))),max=Math.max(1,Math.ceil(list.length/24));page=Math.min(page,max-1);el('grid').replaceChildren();for(let r of list.slice(page*24,(page+1)*24)){let card=document.createElement('article');card.className='tile';let img=document.createElement('img');img.loading='lazy';img.alt=r.title+' — protected preview';img.src=base+'image/'+r.index;let text=document.createElement('div'),title=document.createElement('strong'),sub=document.createElement('small');title.textContent=r.title;sub.textContent=r.collection+' · '+r.department;text.append(title,sub);if(r.price){let p=document.createElement('span');p.className='price';p.textContent=r.price;text.append(p)}card.append(img,text);el('grid').append(card)}el('status').textContent=list.length+' products · private snapshot';el('page').textContent=(page+1)+' / '+max;el('prev').disabled=page===0;el('next').disabled=page>=max-1}el('search').oninput=el('collection').onchange=()=>{page=0;render()};el('prev').onclick=()=>{page--;render()};el('next').onclick=()=>{page++;render()};fetch(base+'data',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error('Session unavailable');return r.json()}).then(v=>{rows=v.items;for(let c of [...new Set(rows.map(r=>r.collection))].sort())el('collection').add(new Option(c,c));render()}).catch(()=>{el('status').textContent='Session unavailable or expired. Ask the owner to start a new session.'})})();</script></body></html>'''
ps=r'''
$script:mobileListener=$null
$script:mobileStage=$null
$script:mobileSession=$null
$mobilePort=8766
$mobilePage=@'
__MOBILE_HTML__
'@
function Test-PrivateIPv4([string]$address) {return ($address -match '^(10\.|192\.168\.|172\.(1[6-9]|2[0-9]|3[01])\.)')}
function Get-MobileNetworks {
    try {
        foreach ($p in @(Get-NetConnectionProfile -ErrorAction Stop | Where-Object {$_.NetworkCategory -eq 'Private'})) {
            foreach ($a in @(Get-NetIPAddress -InterfaceIndex $p.InterfaceIndex -AddressFamily IPv4 -ErrorAction SilentlyContinue)) {
                if ($a.AddressState -eq 'Preferred' -and (Test-PrivateIPv4 $a.IPAddress) -and $a.PrefixLength -ge 8 -and $a.PrefixLength -le 30) {[pscustomobject]@{ip=$a.IPAddress;name=[string]$p.InterfaceAlias;prefix=[int]$a.PrefixLength}}
            }
        }
    } catch {}
}
function Test-MobileSubnet([string]$address,[string]$network,[int]$prefix) {
    try {
        $a=[Net.IPAddress]::Parse($address).GetAddressBytes();$b=[Net.IPAddress]::Parse($network).GetAddressBytes()
        if ($a.Length -ne 4 -or $b.Length -ne 4 -or $prefix -lt 1 -or $prefix -gt 32) {return $false}
        for ($i=0;$i -lt 4;$i++) {
            $bits=[Math]::Min(8,[Math]::Max(0,$prefix-8*$i))
            if ($bits -eq 0) {break}
            $mask=(255 -shl (8-$bits)) -band 255
            if (($a[$i] -band $mask) -ne ($b[$i] -band $mask)) {return $false}
        }
        return $true
    } catch {return $false}
}
function Stop-Mobile {
    if ($null -ne $script:mobileListener) {try {$script:mobileListener.Stop()} catch {}}
    $script:mobileListener=$null;$script:mobileSession=$null;$script:mobileStage=$null
}
function Tick-Mobile {
    if ($null -ne $script:mobileSession -and [DateTime]::UtcNow -ge $script:mobileSession.expires) {Stop-Mobile}
    if ($null -ne $script:mobileStage -and [DateTime]::UtcNow -ge $script:mobileStage.expires) {$script:mobileStage=$null}
}
function Get-MobileStatus {
    $v=@{ok=$true;active=$false;networks=@(Get-MobileNetworks)}
    if ($null -ne $script:mobileSession) {
        $m=$script:mobileSession;$v.active=$true;$v.url='http://'+$m.ip+':'+$mobilePort+'/'+$m.token+'/';$v.count=$m.items.Count;$v.expires=$m.expires.ToString('o')
    }
    return $v
}
function Send-MobileJson($stream,[int]$status,$value) {
    $json=ConvertTo-Json -InputObject $value -Depth 8 -Compress
    Send-Response $stream $status 'application/json; charset=utf-8' ($utf8.GetBytes($json))
}
function Read-MobileOwnerBody($reader,$headers) {
    if ($headers['origin'] -cne "http://127.0.0.1:$port" -or $headers['x-vitocanvas-mobile'] -cne '1' -or $headers['content-type'] -notmatch '^application/json(?:;.*)?$' -or $headers['transfer-encoding']) {throw 'Same-origin mobile request required'}
    [int]$len=0
    if (-not [int]::TryParse([string]$headers['content-length'],[ref]$len) -or $len -lt 2 -or $len -gt 450000) {throw 'Invalid request length'}
    $buf=New-Object char[] $len;$n=$reader.ReadBlock($buf,0,$len)
    if ($n -ne $len) {throw 'Incomplete request'}
    return ((-join $buf) | ConvertFrom-Json -ErrorAction Stop)
}
function Test-MobileJpeg([byte[]]$b) {
    if ($b.Length -lt 16 -or $b.Length -gt 300000 -or $b[0] -ne 255 -or $b[1] -ne 216 -or $b[$b.Length-2] -ne 255 -or $b[$b.Length-1] -ne 217) {return $false}
    $i=2
    while ($i+4 -lt $b.Length) {
        if ($b[$i] -ne 255) {return $false}
        while ($i -lt $b.Length -and $b[$i] -eq 255) {$i++}
        if ($i+2 -ge $b.Length) {return $false}
        $marker=$b[$i];$i++
        if ($marker -eq 218 -or $marker -eq 217) {return $false}
        $len=([int]$b[$i]*256)+[int]$b[$i+1]
        if ($len -lt 2 -or $i+$len -gt $b.Length) {return $false}
        if ($marker -in @(192,193,194)) {
            if ($len -lt 8) {return $false}
            $h=([int]$b[$i+3]*256)+[int]$b[$i+4];$w=([int]$b[$i+5]*256)+[int]$b[$i+6]
            return ($w -eq 640 -and $h -eq 640)
        }
        $i+=$len
    }
    return $false
}
function Invoke-MobileOwner($stream,$reader,$headers,[string]$method,[string]$path) {
    try {
        Tick-Mobile
        if ($path -ceq '/api/mobile/status' -and $method -ceq 'GET') {Send-MobileJson $stream 200 (Get-MobileStatus);return}
        if ($method -cne 'POST') {throw 'Mobile controls require a local POST'}
        $data=Read-MobileOwnerBody $reader $headers
        switch -CaseSensitive ($path) {
            '/api/mobile/begin' {
                $net=@(Get-MobileNetworks | Where-Object {$_.ip -ceq [string]$data.ip} | Select-Object -First 1)
                if ($net.Count -ne 1 -or [int]$data.minutes -notin @(30,60,120) -or [int]$data.count -lt 1 -or [int]$data.count -gt 500) {throw 'Select a private network and valid collection'}
                Stop-Mobile
                $script:mobileStage=@{ip=$net[0].ip;prefix=$net[0].prefix;minutes=[int]$data.minutes;count=[int]$data.count;expires=[DateTime]::UtcNow.AddMinutes(20);items=(New-Object 'System.Collections.Generic.List[object]');bytes=0L}
            }
            '/api/mobile/add' {
                $m=$script:mobileStage
                if ($null -eq $m -or $m.items.Count -ge $m.count) {throw 'No preparation or item limit reached'}
                $title=[string]$data.title;$collection=[string]$data.collection;$department=[string]$data.department;$price=[string]$data.price;$image=[string]$data.image
                if ($title.Length -lt 1 -or $title.Length -gt 160 -or $collection.Length -gt 120 -or $department.Length -gt 60 -or $price.Length -gt 80 -or $image.Length -gt 400023 -or $image -cnotmatch '^data:image/jpeg;base64,[A-Za-z0-9+/=]+$') {throw 'Invalid protected preview'}
                [byte[]]$bytes=[Convert]::FromBase64String($image.Substring(23))
                if (-not (Test-MobileJpeg $bytes) -or ($m.bytes+$bytes.Length) -gt 80000000) {throw 'Preview dimensions or snapshot size exceed limit'}
                $m.items.Add(@{title=$title;collection=$collection;department=$department;price=$price;image=$bytes});$m.bytes+=$bytes.Length
            }
            '/api/mobile/commit' {
                $m=$script:mobileStage
                if ($null -eq $m -or $m.items.Count -lt 1) {throw 'No prepared previews'}
                if (@(Get-MobileNetworks | Where-Object {$_.ip -ceq $m.ip -and $_.prefix -eq $m.prefix}).Count -lt 1) {throw 'Private network changed'}
                [byte[]]$random=New-Object byte[] 24;$rng=[Security.Cryptography.RandomNumberGenerator]::Create()
                try {$rng.GetBytes($random)} finally {$rng.Dispose()}
                $token=([BitConverter]::ToString($random)).Replace('-','').ToLowerInvariant()
                $candidate=[Net.Sockets.TcpListener]::new([Net.IPAddress]::Parse($m.ip),$mobilePort)
                try {$candidate.Start()} catch {$candidate.Stop();throw 'Could not bind private mobile port 8766'}
                $script:mobileListener=$candidate;$script:mobileSession=@{ip=$m.ip;prefix=$m.prefix;token=$token;expires=[DateTime]::UtcNow.AddMinutes($m.minutes);items=$m.items};$script:mobileStage=$null
                Send-MobileJson $stream 200 (Get-MobileStatus);return
            }
            '/api/mobile/stop' {Stop-Mobile}
            default {throw 'Unknown mobile control'}
        }
        Send-MobileJson $stream 200 @{ok=$true}
    } catch {Send-MobileJson $stream 400 @{ok=$false;message=[string]$_.Exception.Message}}
}
function Send-MobilePage($stream,[int]$status,[string]$type,[byte[]]$body) {
    $reason=if($status -eq 200){'OK'}else{'Not Found'}
    $nl=[string][char]13+[char]10
    $headers=@("HTTP/1.1 $status $reason","Content-Type: $type","Content-Length: $($body.Length)",'Connection: close','Cache-Control: no-store','X-Content-Type-Options: nosniff','Referrer-Policy: no-referrer','X-Frame-Options: DENY',"Content-Security-Policy: default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",'','')
    $bytes=$utf8.GetBytes(($headers -join $nl));$stream.Write($bytes,0,$bytes.Length);if($body.Length){$stream.Write($body,0,$body.Length)}
}
function Invoke-MobileClient($client) {
    try {
        Tick-Mobile;$m=$script:mobileSession
        if ($null -eq $m -or -not (Test-MobileSubnet ($client.Client.RemoteEndPoint.Address.ToString()) $m.ip $m.prefix)) {return}
        $client.ReceiveTimeout=500;$client.SendTimeout=1500;$stream=$client.GetStream()
        $nl=[string][char]13+[char]10;$end=$nl+$nl
        $buffer=New-Object byte[] 8192;$used=0;$clock=[Diagnostics.Stopwatch]::StartNew();$complete=$false
        while($used -lt $buffer.Length -and $clock.ElapsedMilliseconds -lt 1800) {
            $n=$stream.Read($buffer,$used,$buffer.Length-$used);if($n -le 0){break};$used+=$n
            $raw=[Text.Encoding]::ASCII.GetString($buffer,0,$used)
            if($raw.Contains($end)){$complete=$true;break}
        }
        if(-not $complete){return}
        $lines=($raw -split $end,2)[0] -split $nl;$parts=$lines[0].Split(' ');$headers=@{}
        foreach($line in ($lines | Select-Object -Skip 1)){$i=$line.IndexOf(':');if($i -gt 0){$headers[$line.Substring(0,$i).ToLowerInvariant()]=$line.Substring($i+1).Trim()}}
        $hostName=$m.ip+':'+$mobilePort;$base='/'+$m.token+'/'
        if($parts.Count -ne 3 -or $parts[0] -cne 'GET' -or $headers['host'] -cne $hostName -or $headers['sec-fetch-site'] -eq 'cross-site' -or ($headers['origin'] -and $headers['origin'] -cne ('http://'+$hostName)) -or -not $parts[1].StartsWith($base,[StringComparison]::Ordinal) -or $headers['transfer-encoding'] -or ($headers['content-length'] -and $headers['content-length'] -ne '0')) {Send-MobilePage $stream 404 'text/plain; charset=utf-8' ($utf8.GetBytes('Not found'));return}
        $route=$parts[1].Substring($base.Length)
        if($route -ceq '') {Send-MobilePage $stream 200 'text/html; charset=utf-8' ($utf8.GetBytes($mobilePage))}
        elseif($route -ceq 'data') {
            $items=@(for($i=0;$i -lt $m.items.Count;$i++){$p=$m.items[$i];@{index=$i;title=$p.title;collection=$p.collection;department=$p.department;price=$p.price}})
            $json=ConvertTo-Json -InputObject @{items=$items} -Depth 5 -Compress
            Send-MobilePage $stream 200 'application/json; charset=utf-8' ($utf8.GetBytes($json))
        }
        elseif($route -cmatch '^image/([0-9]{1,3})$' -and [int]$Matches[1] -lt $m.items.Count) {Send-MobilePage $stream 200 'image/jpeg' $m.items[[int]$Matches[1]].image}
        else {Send-MobilePage $stream 404 'text/plain; charset=utf-8' ($utf8.GetBytes('Not found'))}
    } catch {} finally {$client.Close()}
}
'''.replace('__MOBILE_HTML__',mobile_html)
patch('$listener = [System.Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,$port)',ps+'\n$listener = [System.Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback,$port)')
patch('        $client = $listener.AcceptTcpClient()', '''        Tick-Mobile
        if (-not $listener.Pending()) {
            if ($null -ne $script:mobileListener -and $script:mobileListener.Pending()) {Invoke-MobileClient ($script:mobileListener.AcceptTcpClient())}
            else {Start-Sleep -Milliseconds 35}
            continue
        }
        $client = $listener.AcceptTcpClient()''')
patch("            if ($parts[0] -ne 'GET') { Send-Text $stream 405 'Read only'; continue }",'''            if ($parts[1] -cmatch '^/api/mobile/(status|begin|add|commit|stop)$') {Invoke-MobileOwner $stream $reader $headers $parts[0] $parts[1];continue}
            if ($parts[0] -ne 'GET') { Send-Text $stream 405 'Read only'; continue }''')
patch('} finally { $listener.Stop() }','} finally { Stop-Mobile; $listener.Stop() }')
files['Start-VitoCanvas.ps1']=s.encode()
files['release.json']=json.dumps({'version':'11.1.0','format':1}).encode();pkg=json.loads(files['package.json']);pkg['version']='11.1.0';files['package.json']=json.dumps(pkg).encode();files['sw.js']=re.sub(rb'vitocanvas-live-v[^"\']+',b'vitocanvas-live-v11.1.0',files['sw.js'],count=1)
with zipfile.ZipFile(sys.argv[2],'w',compression=zipfile.ZIP_DEFLATED) as z:
    for n in sorted(expected):z.writestr(n,files[n])
print('Mobile Connect package:',hashlib.sha256(open(sys.argv[2],'rb').read()).hexdigest())
