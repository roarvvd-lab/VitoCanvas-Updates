'use strict';
const fs=require('node:fs/promises');
const assert=require('node:assert/strict');
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 const profile=process.argv[2],target=process.argv[3]||'127.0.0.1:8765';let tab;
 for(let i=0;i<80;i++){try{const port=Number((await fs.readFile(profile+'/DevToolsActivePort','utf8')).split('\n')[0]);tab=(await(await fetch('http://127.0.0.1:'+port+'/json/list')).json()).find(t=>t.type==='page'&&t.url.includes(target));if(tab)break}catch{}await sleep(250)}
 assert(tab,'Browser unavailable');const ws=new WebSocket(tab.webSocketDebuggerUrl);
 await new Promise((r,j)=>{ws.addEventListener('open',r,{once:true});ws.addEventListener('error',j,{once:true})});
 let n=0;const pending=new Map();
 ws.addEventListener('message',e=>{const m=JSON.parse(e.data);if(pending.has(m.id)){const p=pending.get(m.id);pending.delete(m.id);m.error?p.reject(Error(m.error.message)):p.resolve(m.result)}});
 const call=(method,params={})=>new Promise((resolve,reject)=>{let id=++n;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}))});
 async function evaluate(expression){const r=await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value}
 async function checkFit(){assert(await evaluate(`(()=>{const hosts=[document.querySelector('.inspector-preview'),...document.querySelectorAll('#grid .media')];return hosts.every(h=>{const i=h.querySelector('img');if(!i||i.hidden)return true;const a=h.getBoundingClientRect(),b=i.getBoundingClientRect();return a.width>0&&Math.abs(a.width-a.height)<2&&b.width<=a.width*.91&&b.height<=a.height*.91&&Math.abs((a.left+a.right)-(b.left+b.right))<2&&Math.abs((a.top+a.bottom)-(b.top+b.bottom))<2&&getComputedStyle(i).objectFit==='contain'})})()`),'Preview must stay square, centered and inset without cropping')}
 async function until(expr){for(let i=0;i<80;i++){if(await evaluate(expr))return;await sleep(250)}throw Error('Timed out: '+expr)}
 try{
 await call('Emulation.setDeviceMetricsOverride',{width:1440,height:900,deviceScaleFactor:1,mobile:false});
 await until("document.querySelectorAll('#grid .product').length>0 && document.querySelector('.dash-logo').naturalWidth>0");
 assert(await evaluate("!!document.querySelector('link[href=\"./desktop-signature.css\"]').sheet"));
 const brandFiles=await evaluate("(async()=>{const files=['./brand/vitovision-approved.webp','./brand/little-roar-approved.webp'];return Promise.all(files.map(async p=>{const r=await fetch(p);return r.ok&&(r.headers.get('content-type')||'').includes('image/webp')}))})()");
 if(brandFiles.some(Boolean)){
  assert(brandFiles.every(Boolean),'Both approved logos must be published together');
  await until("['companySidebarLogo','roarLogo'].every(id=>{const i=document.getElementById(id);return i&&!i.hidden&&i.naturalWidth>0&&getComputedStyle(i).objectFit==='contain'})");
  assert(await evaluate("document.getElementById('companyWordmark').hidden"));
  console.log('PASS: both approved brand assets loaded; original proportions preserved.');
 }else console.log('Brand positions ready; approved image files not yet present.');
 assert.equal(await evaluate("document.querySelectorAll('header img').length"),1);
 assert(await evaluate("document.querySelector('header img').classList.contains('dash-logo')"));
 await until("['featuredApparel','featuredApparelSecond','featuredAccessory','featuredPrint','roarLogo'].every(id=>{const i=document.getElementById(id);return i&&!i.hidden&&i.naturalWidth>0})");
 assert.equal(await evaluate("document.querySelectorAll('.showroom-panel').length"),4);
 assert(await evaluate(`(async()=>{const c=await(await fetch('./catalog.json')).json();for(const [id,title,mode] of [['featuredApparel','Glossy Heart Emblem - Ruby Green and Silver','mock'],['featuredApparelSecond','Gamer Lyfe Retro Skateboarder Sunset','mock'],['featuredAccessory','03 Interlocking Hearts','art'],['featuredPrint','New Orleans Graffiti Skyline - Red Black and Silver','art']]){const m=c.items.find(x=>x.title===title),d=await(await fetch('./'+c.parts[m.part])).json(),p=d.items[m.index];if(document.getElementById(id).src!==(mode==='mock'?p.previews['#17181c']:p.art))return false}return true})()`));
 console.log('PASS: only VitoCanvas logo in header; all four creative panels populated with original public artwork and merchandise.');
 await until("['heroMain','heroSide','idrenFeatureArt','idrenFeatureShirt','gamerFeatureArt','gamerFeatureShirt'].every(id=>{const i=document.getElementById(id);return i&&i.complete&&i.naturalWidth>0})");
 assert(await evaluate("document.querySelector('h1').textContent.includes('Creativity')&&document.querySelector('.flagship-hero').getBoundingClientRect().width>900"));
 assert(await evaluate("document.querySelector('.public-summary').hidden"));
 await evaluate("if(document.querySelector('#heroToggle').getAttribute('aria-pressed')==='false')document.querySelector('#heroToggle').click();true");
 await evaluate("document.querySelector('#heroNext').click();true");
 await until("document.querySelector('#heroEdition').textContent==='02 / 03'&&document.querySelector('#heroMain').naturalWidth>0");
 await evaluate("document.querySelector('#heroPrev').click();true");
 await until("document.querySelector('#heroEdition').textContent==='01 / 03'");
 await evaluate("document.querySelectorAll('#homeFeatured img').forEach(i=>i.loading='eager');true");
 await until("document.querySelectorAll('#homeFeatured .featured-work').length===4&&Array.from(document.querySelectorAll('#homeFeatured img')).every(i=>i.complete&&i.naturalWidth>0)");
 await evaluate("document.querySelector('[data-home-browse=\\\"Idren Love\\\"]').click();true");
 assert.equal(await evaluate("document.querySelector('#status').textContent"),'96 products · browse only');
 await evaluate("document.querySelector('#sidebarAll').click();true");
 console.log('PASS: flagship hero, original brand artwork, slideshow controls, curated merchandise, and promotional collection links.');

 await evaluate("document.querySelector('#shareQr').click();true");
 await until("document.querySelector('#shareDialog').open&&document.querySelector('#shareDialog img').naturalWidth>0");
 assert.equal(await evaluate("document.querySelector('#shareUrl').href"),'https://vitocanvas-updates.roarvvd.workers.dev/');
 assert(await evaluate("document.querySelector('#shareDialog a[download]').href.endsWith('/showroom-qr.svg')"));
 await evaluate("document.querySelector('#closeShareQr').click();true");
 assert(await evaluate("!document.querySelector('#shareDialog').open"));
 console.log('PASS: Share QR dialog opens, QR image loads, correct public URL and save action, dialog closes.');
 assert.equal(await evaluate("Number(document.querySelector('#publicCount').textContent)"),134);
 let total=0;
 for(let page=0;page<30;page++){
  await evaluate("document.querySelectorAll('#grid img').forEach(i=>i.loading='eager');true");
  await until("Array.from(document.querySelectorAll('#grid img')).every(i=>i.complete&&i.naturalWidth>0)");
  total+=await evaluate("document.querySelectorAll('#grid .product').length");
  if(await evaluate("document.querySelector('#next').disabled"))break;
  await evaluate("document.querySelector('#next').click();true");
 }
 assert.equal(total,134);
 await until("document.querySelectorAll('#collectionCards .collection-card').length===4&&Array.from(document.querySelectorAll('#collectionCards img')).every(i=>i.complete&&i.naturalWidth>0)");
 assert(await evaluate("!document.querySelector('#collectionShowcase').hidden&&document.querySelector('#collectionShortcuts').textContent.includes('Egyptian (16)')&&document.querySelector('#collectionShortcuts').textContent.includes('Heart Emblems (16)')"));
 assert(await evaluate("Array.from(document.querySelectorAll('#sidebarCollections .folder-select')).some(b=>b.textContent.includes('Egyptian'))"));
 await evaluate("Array.from(document.querySelectorAll('#collectionCards .collection-card')).find(b=>b.dataset.folderKey==='Idren Love').click();true");
 assert.equal(await evaluate("document.querySelectorAll('#collectionCards .collection-card').length"),9);
 await evaluate("Array.from(document.querySelectorAll('#collectionCards .collection-card')).find(b=>b.dataset.folderKey==='path:'+JSON.stringify(['Idren Love','Egyptian'])).click();true");
 assert.equal(await evaluate("document.querySelectorAll('#grid .product').length"),16);
 assert.equal(await evaluate("document.querySelectorAll('#collectionCards .collection-card').length"),1);
 await evaluate("document.querySelector('#collectionUp').click();true");
 assert.equal(await evaluate("document.querySelectorAll('#collectionCards .collection-card').length"),9);
 await evaluate("document.querySelector('#collectionUp').click();true");
 assert.equal(await evaluate("document.querySelectorAll('#collectionCards .collection-card').length"),4);
 console.log('PASS: visual directory and all subcollection shortcuts are visible on first load; brand, theme and parent navigation work.');

 await evaluate("document.querySelector('[data-collection-key=\\\"Idren Love\\\"]').click();true");
 assert.equal(await evaluate("document.querySelector('#status').textContent"),'96 products · browse only');
 await evaluate("document.querySelector('#collection').value='path:'+JSON.stringify(['Idren Love','Egyptian']);document.querySelector('#collection').onchange();true");
 assert.equal(await evaluate("document.querySelectorAll('#grid .product').length"),16);
 assert.equal(await evaluate("document.querySelector('#collectionTrail').textContent"),'Apparel / Idren Love / Egyptian');
 await evaluate("document.querySelector('#collection').value='path:'+JSON.stringify(['Idren Love','Mardi Gras','Queens']);document.querySelector('#collection').onchange();true");
 assert.equal(await evaluate("document.querySelectorAll('#grid .product').length"),4);
 await evaluate("document.querySelector('#search').value='Masquerade';document.querySelector('#search').oninput();true");
 assert(await evaluate("document.querySelectorAll('#grid .product').length>0&&document.querySelectorAll('#grid .product').length<=4"));
 console.log('PASS: nested folders, parent counts, exact Egyptian and Mardi Gras/Queens branches, scoped search and breadcrumb.');

 await checkFit();
 await evaluate("document.querySelector('#sidebarAll').click();document.querySelector('#grid .media').click();true");
 await until("document.querySelector('#inspectorImage').naturalWidth>0&&!document.querySelector('#inspectorImage').hidden");
 assert(await evaluate("document.querySelector('#inspectorName').textContent.length>0"));
 await until("document.querySelectorAll('#grid .product:first-child .swatch').length===12");
 assert.equal(await evaluate("document.querySelector('#viewMock').getAttribute('aria-pressed')"),'true');
 assert.equal(await evaluate("document.querySelectorAll('#inspectorColors .swatch').length"),12);
 assert.equal(await evaluate("document.querySelector('#catalogMock').getAttribute('aria-pressed')"),'true');
 assert(await evaluate(`(async()=>{const c=await (await fetch('./catalog.json')).json(),m=c.items[0],d=await(await fetch('./'+c.parts[m.part])).json(),p=d.items[m.index];return document.querySelector('#grid .product:first-child img').src===p.previews['#17181c']&&document.querySelector('#inspectorImage').src===p.previews['#17181c']})()`));
 await checkFit();
 const oldImage=await evaluate("document.querySelector('#grid .product:first-child img').src");
 await evaluate("document.querySelector('#grid .product:first-child .swatch:nth-child(2)').click();true");
 assert.equal(await evaluate("document.querySelector('#grid .product:first-child .swatch:nth-child(2)').getAttribute('aria-pressed')"),'true');
 assert.notEqual(await evaluate("document.querySelector('#grid .product:first-child img').src"),oldImage);
 await evaluate("document.querySelector('#grid .product:first-child .media').click();true");
 await until("document.querySelector('#inspectorColors .swatch:nth-child(2)')?.getAttribute('aria-pressed')==='true'");
 assert.equal(await evaluate("document.querySelector('#inspectorImage').src===document.querySelector('#grid .product:first-child img').src"),true);
 await evaluate("document.querySelector('#viewArt').click();true");
 assert.equal(await evaluate("document.querySelector('#viewArt').getAttribute('aria-pressed')"),'true');
 await checkFit();
 await evaluate("document.querySelector('#catalogArt').click();true");
 await until("document.querySelector('#grid .product:first-child img').complete&&document.querySelector('#grid .product:first-child img').naturalWidth>0");
 assert(await evaluate(`(async()=>{const c=await (await fetch('./catalog.json')).json(),m=c.items[0],d=await(await fetch('./'+c.parts[m.part])).json();return document.querySelector('#grid .product:first-child img').src===d.items[m.index].art})()`));
 await evaluate("document.querySelector('#catalogMock').click();true");
 await until("document.querySelectorAll('#grid .product:first-child .swatch').length===12");
 await call('Emulation.setDeviceMetricsOverride',{width:800,height:900,deviceScaleFactor:1,mobile:false});
 assert.equal(await evaluate("getComputedStyle(document.querySelector('#publicInspector')).display!=='none'"),true);
 await evaluate("document.querySelector('#sidebarCollections .folder-select').click();true");
 assert(await evaluate("document.querySelector('#collection').value.length>0"));
 await call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});
 await sleep(500);
 await checkFit();
 assert(await evaluate("document.documentElement.scrollWidth<=innerWidth+2"),'Mobile horizontal overflow');
 assert(await evaluate("!document.querySelector('input[type=file],#owner,#studio,#purchase,#checkout')"),'Private controls exposed');
 console.log('PASS: original logo/style loaded, all 134 previews decoded, sidebar and inspector operational, 12 garment swatches, mockup and artwork views, tablet/mobile inspector, centered inset preview geometry, actual garment JPEG and artwork source equality, no private controls.');
 }finally{ws.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
