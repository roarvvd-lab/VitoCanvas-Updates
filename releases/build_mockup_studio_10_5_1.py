import sys,zipfile,json,re,hashlib
expected={'index.template.html','Start-VitoCanvas.ps1','server.js','package.json','manifest.webmanifest','icon-192.png','icon-512.png','sw.js','release.json'}
with zipfile.ZipFile(sys.argv[1]) as z:
    assert set(z.namelist())==expected and len(z.namelist())==len(expected) and z.testzip() is None
    files={n:z.read(n) for n in expected}
assert json.loads(files['release.json'])=={'version':'10.4.0','format':1}
s=files['index.template.html'].decode()
def patch(a,b):
    global s
    assert s.count(a)==1,(a[:100],s.count(a))
    s=s.replace(a,b)
patch('VitoCanvas V10.4 · Books & Inventory','VitoCanvas V10.5.1 · Advanced Mockup Studio')
patch('<div class="ownerlist" id="ownerList"></div>','<button type="button" id="advancedMockupOpen" class="primary full">Open Advanced Product Mockup Studio</button><div class="ownerlist" id="ownerList"></div>')
patch("||$('studio').open||$('sampleEditor').open", "||$('studio').open||document.getElementById('advancedMockup')?.open||$('sampleEditor').open")
patch("clone.dataset.publicPreview='protected-v1';","clone.dataset.publicPreview='protected-v1';clone.querySelector('#advancedMockup')?.remove();clone.querySelector('#advancedMockupOpen')?.remove();")
markup='''<dialog class="dialog studio" id="advancedMockup"><div class="modalhead"><div class="vc-modal-brand"><span class="vc-overline">STUDIO / PRODUCT PRESENTATION LAB</span><h2>Advanced Mockup Studio</h2><p>Design beyond the T-shirt.</p></div><button id="amClose" type="button" aria-label="Close">✕</button></div><div class="modalbody"><div class="am-layout"><div><canvas id="amCanvas" width="1600" height="1600" aria-label="Product mockup preview"></canvas><p class="small">Drag the artwork to position it. Built-in templates are illustrative product renders; upload a blank photo for photographic presentation.</p><div class="am-actions"><button type="button" id="amExport" class="primary">Export PNG</button><button type="button" id="amSave">Save non-apparel product preview</button><button type="button" id="amReset">Reset placement</button></div></div><div class="am-controls"><label class="field"><span>Artwork from your catalog</span><select id="amProduct"></select></label><label class="field"><span>Or choose a local artwork image</span><input id="amArt" type="file" accept="image/png,image/jpeg,image/webp"></label><label class="field"><span>Product template</span><select id="amKind"><option value="hoodie">Hoodie</option><option value="sweatshirt">Crewneck sweatshirt</option><option value="cap">Cap</option><option value="tote">Tote bag</option><option value="mug">Mug</option><option value="book">Book</option><option value="frame">Framed artwork</option><option value="photo">Custom blank photo</option></select></label><label class="field"><span>Custom blank product photo</span><input id="amPhoto" type="file" accept="image/png,image/jpeg,image/webp"></label><div class="am-colors"><label class="field"><span>Product color</span><input id="amColor" type="color" value="#28292d"></label><label class="field"><span>Backdrop</span><select id="amBg"><option value="graphite">Graphite</option><option value="ivory">Ivory</option><option value="red">Signature red</option><option value="transparent">Transparent</option></select></label></div><div id="amSliders"></div><p id="amStatus" class="notice" role="status"></p><p class="small">PNG export is a 1600 × 1600 presentation image, not a print master. Hoodie and sweatshirt previews do not change shirt prices or create new garment variants. Saving replaces only the selected non-apparel product's display mockup.</p></div></div></div></dialog>'''
css='''<style>#advancedMockup{width:min(1060px,96vw);max-width:96vw}#amCanvas{width:100%;height:auto;display:block;border:1px solid #5a5961;border-radius:14px;background:repeating-conic-gradient(#29292d 0% 25%,#333338 0% 50%) 50%/24px 24px;touch-action:none}.am-layout{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:18px}.am-controls{border:1px solid #505057;border-radius:12px;padding:15px;background:linear-gradient(135deg,#29292f,#16161a)}.am-actions,.am-colors{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}.am-colors>*{flex:1;min-width:100px}#amColor{width:100%;height:40px}.am-range{display:grid;grid-template-columns:1fr auto;gap:4px;margin:10px 0;font-size:12px}.am-range input{grid-column:1/-1;width:100%;accent-color:#dc293d}.am-range output{color:#ffb5bd}.am-actions button{white-space:normal}#amStatus{min-height:2.5em}@media(max-width:720px){.am-layout{grid-template-columns:1fr}.am-controls{padding:10px}}</style>'''
js=r'''<script>(function(){
if(!ownerMode||protectedStore)return;
const $m=id=>document.getElementById(id), dlg=$m('advancedMockup'), cv=$m('amCanvas'), ctx=cv.getContext('2d');
const presets={hoodie:[500,505,285,260],sweatshirt:[500,465,310,280],cap:[500,420,245,120],tote:[500,570,350,325],mug:[460,505,245,270],book:[465,485,340,520],frame:[500,480,460,440],photo:[500,500,450,450]};
const controls=[['X','Horizontal',0,100,1],['Y','Vertical',0,100,1],['W','Scale',15,180,1],['R','Rotation',-45,45,1],['O','Opacity',20,100,1]];
const state={image:null,photo:null,product:null,x:50,y:50,w:100,r:0,o:100,seq:0,photoSeq:0,busy:false,drag:null};
$m('amSliders').innerHTML=controls.map(([k,t,min,max,step])=>'<label class="am-range"><span>'+t+'</span><output id="am'+k+'Val"></output><input type="range" id="am'+k+'" min="'+min+'" max="'+max+'" step="'+step+'"></label>').join('');
function status(t){$m('amStatus').textContent=t}
function preset(){let p=presets[$m('amKind').value];Object.assign(state,{x:p[0]/10,y:p[1]/10,w:100,r:0,o:100});draw()}
function path(d,fill,stroke,width=2){let p=new Path2D(d);if(fill){ctx.fillStyle=fill;ctx.fill(p)}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.stroke(p)}}
function rr(x,y,w,h,r,fill,stroke){ctx.beginPath();ctx.roundRect(x,y,w,h,r);if(fill){ctx.fillStyle=fill;ctx.fill()}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=2;ctx.stroke()}}
function ell(x,y,rx,ry,fill){ctx.beginPath();ctx.ellipse(x,y,rx,ry,0,0,Math.PI*2);ctx.fillStyle=fill;ctx.fill()}
function colorShift(c,m){let n=parseInt(c.slice(1),16);return 'rgb('+[n>>16&255,n>>8&255,n&255].map(v=>Math.max(0,Math.min(255,Math.round(v*m)))).join(',')+')'}
function grad(c,x=200,y=220,x2=780,y2=780){let g=ctx.createLinearGradient(x,y,x2,y2);g.addColorStop(0,colorShift(c,1.5));g.addColorStop(.32,c);g.addColorStop(.73,colorShift(c,.87));g.addColorStop(1,colorShift(c,.55));return g}
function line(d,c='#ffffff20',w=3){path(d,null,c,w)}
function fit(img,x,y,w,h){if(!img)return;let k=Math.min(w/img.naturalWidth,h/img.naturalHeight);ctx.drawImage(img,x+(w-img.naturalWidth*k)/2,y+(h-img.naturalHeight*k)/2,img.naturalWidth*k,img.naturalHeight*k)}
function surface(kind,c){const g=grad(c),edge=colorShift(c,.55),light=colorShift(c,1.38);if(kind==='photo'){fit(state.photo,60,60,880,880);return;}
ctx.save();ctx.shadowColor='#0007';ctx.shadowBlur=20;ctx.shadowOffsetY=12;
switch(kind){
case 'hoodie':
path('M366 270 Q327 214 356 147 Q389 78 500 85 Q611 78 644 147 Q673 214 634 270 L702 296 831 411 741 700 662 673 665 834 335 834 338 673 259 700 169 411 298 296 Z',g,edge,3);ctx.restore();ctx.save();path('M366 270 Q368 164 500 146 Q632 164 634 270 Q570 303 500 290 Q430 303 366 270 Z',edge,light,2);line('M438 278 L422 410 M562 278 L578 410','#c5c0b7',4);path('M405 649 L595 649 644 748 Q500 778 356 748 Z',colorShift(c,.82),light,2);line('M335 809 H665 M280 660 L338 640 M720 660 L662 640',light);break;
case 'sweatshirt':
path('M397 216 Q500 280 603 216 L705 260 846 408 746 660 665 632 665 813 335 813 335 632 254 660 154 408 295 260 Z',g,edge,3);ctx.restore();ctx.save();path('M397 216 Q500 279 603 216 L590 248 Q500 307 410 248 Z',edge,light,2);line('M335 787 H665 M270 629 L330 610 M730 629 L670 610',light);break;
case 'cap':
path('M233 477 Q206 221 413 175 Q592 117 717 285 Q767 374 724 492 L233 492 Z',g,edge,3);ctx.restore();ctx.save();path('M249 473 Q507 429 725 492 Q839 519 832 588 Q792 674 502 654 Q338 638 249 473 Z',grad(c,240,460,810,660),edge,3);line('M413 177 Q455 255 434 469 M608 207 Q573 308 585 457',light,2);ell(500,162,18,8,light);line('M315 552 Q520 644 773 584',light,2);break;
case 'tote':
path('M343 292 C343 89 657 89 657 292 L608 292 C608 149 392 149 392 292 Z',g,edge,2);rr(236,272,528,547,20,g,edge);ctx.restore();ctx.save();line('M254 304 H746 M261 319 V791 M739 319 V791 M264 791 H736',light,3);line('M349 280 V340 M392 280 V340 M608 280 V340 M650 280 V340',edge,4);break;
case 'mug':
path('M687 326 C878 253 892 633 682 628 L682 571 C814 585 817 372 687 389 Z',g,edge,3);path('M232 282 L687 282 660 731 Q460 802 260 731 Z',grad(c,235,380,690,390),edge,3);ctx.restore();ctx.save();ell(460,282,228,59,light);ell(460,284,202,43,edge);line('M263 709 Q460 763 659 709',light,3);break;
case 'book':
path('M292 177 L648 155 729 205 729 794 327 848 285 802 Z',edge,'#777',2);path('M648 165 L718 212 718 785 647 805 Z','#e6e0d4','#aca69a',2);for(let y=225;y<785;y+=9)line('M654 '+y+' L716 '+(y-14),'#b9b2a5',1);path('M288 170 L650 153 650 807 288 825 Z',g,edge,3);ctx.restore();ctx.save();rr(300,180,24,633,4,colorShift(c,.75));line('M329 183 L329 804',light,2);break;
case 'frame':
rr(200,173,600,614,9,g,edge);ctx.restore();ctx.save();rr(222,195,556,570,3,'#d7d2c5','#9f9a91');rr(252,225,496,510,2,'#f5f1e7','#aaa398');line('M204 177 L222 195 M796 177 L778 195 M204 783 L222 765 M796 783 L778 765',light,4);break;
default:break;
}
ctx.restore();
}
function draw(){const k=$m('amKind').value,p=presets[k],bg=$m('amBg').value,c=$m('amColor').value;ctx.setTransform(1.6,0,0,1.6,0,0);ctx.clearRect(0,0,1000,1000);
if(bg!=='transparent'){let g=ctx.createRadialGradient(410,280,40,500,500,720);let colors={graphite:['#565860','#101116'],ivory:['#fdfaf2','#b6b1a7'],red:['#8e3442','#180d13']}[bg];g.addColorStop(0,colors[0]);g.addColorStop(1,colors[1]);ctx.fillStyle=g;ctx.fillRect(0,0,1000,1000);if(k!=='photo')ell(500,865,330,26,'#0003')}
surface(k,c);if(state.image){ctx.save();ctx.beginPath();ctx.rect(p[0]-p[2]/2,p[1]-p[3]/2,p[2],p[3]);ctx.clip();ctx.translate(state.x*10,state.y*10);ctx.rotate(state.r*Math.PI/180);ctx.globalAlpha=state.o/100;let scale=Math.min(p[2]/state.image.naturalWidth,p[3]/state.image.naturalHeight)*state.w/100;let w=state.image.naturalWidth*scale,h=state.image.naturalHeight*scale;ctx.drawImage(state.image,-w/2,-h/2,w,h);ctx.restore()}
for(let [key] of controls){let v=state[key.toLowerCase()];$m('am'+key).value=v;$m('am'+key+'Val').value=v+(key==='R'?'°':'%')}
$m('amSave').disabled=state.busy||!state.image||!state.product||!products.some(p=>p.id===state.product&&nonApp(p));$m('amExport').disabled=state.busy||!state.image||(k==='photo'&&!state.photo);}
async function loadArt(src,id){let ticket=++state.seq;state.image=null;state.product=null;draw();if(!src)return;try{let image=await previewImage(src);if(ticket!==state.seq||!dlg.open)return;state.image=image;state.product=id;status('Artwork ready. Position it within the printable area.');draw()}catch(e){if(ticket===state.seq)status('Could not read artwork: '+e.message)}}
function chooseProduct(){let p=products.find(x=>x.id===$m('amProduct').value);if(p){let d=departmentOf(p);if(d==='Books')$m('amKind').value='book';else if(d==='Art & Prints')$m('amKind').value='frame';else if(d==='Accessories')$m('amKind').value='tote';preset();loadArt(p.art,p.id)}else loadArt(null,null)}
$m('advancedMockupOpen').onclick=()=>{if(!ownerMode)return;let select=$m('amProduct');select.replaceChildren(new Option('Choose catalog artwork…',''));for(let p of products)select.add(new Option(p.title+' · '+departmentOf(p),p.id));state.image=null;state.photo=null;state.product=null;$m('amArt').value='';$m('amPhoto').value='';$m('amKind').value='hoodie';status('Choose artwork to begin.');$('owner').close();dlg.showModal();preset()};
$m('amClose').onclick=()=>{if(!state.busy)dlg.close()};dlg.addEventListener('cancel',e=>{if(state.busy)e.preventDefault()});dlg.addEventListener('close',()=>{state.seq++;state.photoSeq++;state.image=null;state.photo=null;state.product=null;state.drag=null;ctx.clearRect(0,0,1000,1000);ownerList();$('owner').showModal()});
$m('amProduct').onchange=()=>{$m('amArt').value='';chooseProduct()};$m('amKind').onchange=preset;$m('amReset').onclick=preset;$m('amColor').oninput=draw;$m('amBg').onchange=draw;
for(let [key] of controls)$m('am'+key).oninput=()=>{state[key.toLowerCase()]=Number($m('am'+key).value);draw()};
$m('amArt').onchange=async()=>{const f=$m('amArt').files[0];if(!f)return;let ticket=++state.seq;state.image=null;state.product=null;$m('amProduct').value='';draw();try{if(f.size>25*1024*1024)throw Error('Maximum artwork file size is 25 MB.');let src=await readImage(f);if(ticket===state.seq&&dlg.open)await loadArt(src,null)}catch(e){if(ticket===state.seq)status(e.message)}};
$m('amPhoto').onchange=async()=>{let f=$m('amPhoto').files[0];if(!f)return;let ticket=++state.photoSeq;try{if(f.size>25*1024*1024)throw Error('Maximum photo size is 25 MB.');let image=await previewImage(await readImage(f));if(ticket!==state.photoSeq||!dlg.open)return;state.photo=image;$m('amKind').value='photo';preset();status('Blank photo ready. Position the artwork on the product.')}catch(e){if(ticket===state.photoSeq)status(e.message)}};
cv.onpointerdown=e=>{if(!state.image||state.busy)return;state.drag={id:e.pointerId,x:e.clientX,y:e.clientY,px:state.x,py:state.y};cv.setPointerCapture(e.pointerId)};
cv.onpointermove=e=>{let d=state.drag;if(!d||d.id!==e.pointerId)return;let b=cv.getBoundingClientRect();state.x=Math.round(clamp(d.px+(e.clientX-d.x)/b.width*100,0,100));state.y=Math.round(clamp(d.py+(e.clientY-d.y)/b.height*100,0,100));draw()};cv.onpointerup=cv.onpointercancel=cv.onlostpointercapture=()=>state.drag=null;
$m('amExport').onclick=()=>{if(!state.image||state.busy||!dlg.open)return;cv.toBlob(b=>{if(b)download(b,'VitoCanvas-'+$m('amKind').value+'-mockup.png');else status('PNG export failed.')},'image/png')};
$m('amSave').onclick=async()=>{if(!ownerMode||state.busy||!state.image)return;let p=products.find(x=>x.id===state.product);if(!p||!nonApp(p))return;if($m('amKind').value==='photo'&&!state.photo){status('Upload a blank photo first.');return}if(!confirm('Replace only the display mockup for '+p.title+'? The original artwork and price will be retained.'))return;state.busy=true;draw();let old={finished:p.finished,mockType:p.mockType};try{p.finished=cv.toDataURL('image/png');p.mockType='finished';if(!await persist())throw Error('Could not save mockup.');render();status('Saved locally. Original artwork and pricing retained.')}catch(e){Object.assign(p,old);status(e.message)}finally{state.busy=false;draw()}};
})();</script>'''
patch('</head><body>',css+'</head><body>')
patch('</body></html>',markup+js+'</body></html>')
assert s.count('<script id="seed" type="application/json">__VITOCANVAS_PRIVATE_SEED__</script>')==1
files['index.template.html']=s.encode();files['release.json']=json.dumps({'version':'10.5.1','format':1}).encode();pkg=json.loads(files['package.json']);pkg['version']='10.5.1';files['package.json']=json.dumps(pkg).encode();files['sw.js']=re.sub(rb'vitocanvas-live-v[^"\']+',b'vitocanvas-live-v10.5.1',files['sw.js'],count=1)
with zipfile.ZipFile(sys.argv[2],'w',compression=zipfile.ZIP_DEFLATED) as z:
    for n in sorted(expected):z.writestr(n,files[n])
print('Advanced Mockup Studio package:',hashlib.sha256(open(sys.argv[2],'rb').read()).hexdigest())
