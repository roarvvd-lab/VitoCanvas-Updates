'use strict';
// Offline launch preflight. Does not upload, alter files or enable payment.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const colors = ['#17181c','#f4f3ed','#8b8d91','#414248','#ba2634','#74283e','#2456b1','#25334d','#265740','#633a82','#c3a88b','#d8a52a'];
const departments = ['Apparel','Books','Accessories','Art & Prints','Other Products'];
const fields = new Set(['id','title','brand','collectionFolder','department','theme','audience','sale','color','mockType','protectedPreview','art','previews','samplePages']);
function jpegDimensions(src){
  assert(typeof src==='string' && /^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/.test(src),'Non-JPEG product preview');
  assert(src.length<=2000000,'Preview exceeds size limit');
  const b=Buffer.from(src.slice(23),'base64');
  assert(b[0]===255&&b[1]===216&&b.at(-2)===255&&b.at(-1)===217,'Invalid JPEG framing');
  let p=2;
  while(p+4<b.length){
    assert(b[p]===255,'Invalid JPEG marker');
    while(b[p]===255)p++;
    const marker=b[p++]; if(marker===218||marker===217)break;
    const n=b.readUInt16BE(p);assert(n>=2&&p+n<=b.length,'Invalid JPEG segment');
    if([192,193,194,195,197,198,199,201,202,203,205,206,207].includes(marker)){
      assert(n>=8,'Invalid JPEG frame');const h=b.readUInt16BE(p+3),w=b.readUInt16BE(p+5);assert(w>0&&h>0&&w<=640&&h<=640,'Preview is not within 640px limit');return [w,h];
    }
    p+=n;
  }
  throw Error('Missing JPEG frame');
}
function check(html){
  assert(/<html\b[^>]*\bdata-public-preview=["']protected-v1["']/i.test(html),'Not an exported protected storefront');
  const seeds=[...html.matchAll(/<script\b[^>]*\bid=["']seed["'][^>]*>([\s\S]*?)<\/script>/gi)];assert(seeds.length===1,'Expected exactly one catalog seed');
  const data=JSON.parse(seeds[0][1]);assert(Array.isArray(data)&&data.length>0,'No public products to launch');
  const ids=new Set();let books=0,samples=0,ready=0;
  for(const p of data){
    assert(p&&typeof p==='object'&&Object.keys(p).every(k=>fields.has(k)),'Unexpected private or unsupported catalog field');
    assert(typeof p.id==='string'&&p.id&&!ids.has(p.id),'Duplicate or missing product ID');ids.add(p.id);
    assert(typeof p.title==='string'&&p.title.trim()&&!/chatgpt image|analysis output|image-gen|^untitled/i.test(p.title),'Unreviewed product title');
    assert(p.protectedPreview===true&&p.mockType==='protected','Unprotected product');
    assert(departments.includes(p.department),'Unknown department');
    const apparel=p.department==='Apparel';
    const expected=apparel?colors:['#17181c'];
    assert(p.previews&&Object.keys(p.previews).length===expected.length&&expected.every(c=>Object.hasOwn(p.previews,c)),'Incomplete product preview set');
    jpegDimensions(p.art);for(const img of Object.values(p.previews))jpegDimensions(img);
    if(p.department==='Books')books++;
    if(Object.hasOwn(p,'samplePages')){assert(p.department==='Books'&&Array.isArray(p.samplePages)&&p.samplePages.length<=6,'Invalid book samples');for(const img of p.samplePages){jpegDimensions(img);samples++}}
    const sale=p.sale;assert(sale&&Object.keys(sale).every(k=>['enabled','sizes','colors','cents'].includes(k))&&typeof sale.enabled==='boolean'&&Array.isArray(sale.sizes)&&Array.isArray(sale.colors),'Invalid sale configuration');
    const sizes=apparel?(p.audience==='Youth'?['XXS','XS','S','M','L','XL']:['S','M','L','XL','2XL','3XL','4XL']):['Standard'];
    assert(sale.sizes.every(x=>sizes.includes(x))&&sale.colors.every(x=>expected.includes(x)),'Invalid product variants');
    if(apparel){assert(['Gamer Lyfe','Idren Love','Mardi Gras','Streetwear'].includes(p.collectionFolder||p.brand),'Unknown apparel collection');if(sale.enabled){assert(['Kings','Queens','Unisex','Youth'].includes(p.audience),'Unclassified apparel');if(sale.sizes.length&&sale.colors.length)ready++;}}
    else if(sale.enabled){assert(Number.isSafeInteger(sale.cents)&&sale.cents>0&&sale.cents<=10000000,'Invalid non-apparel retail price');if(sale.sizes.length&&sale.colors.length)ready++;}
  }
  assert(ready>0,'No priced, available products');
  return {products:data.length,books,samples,ready};
}
if(require.main===module){try{const file=process.argv[2];assert(file,'Usage: node check-storefront.cjs path/to/exported/index.html');const result=check(fs.readFileSync(path.resolve(file),'utf8'));console.log('PASS: catalog structure, preview types/dimensions, collection categories and availability checks');console.log(JSON.stringify(result));console.log('Manual review still required: watermark appearance, full HTML for private data, shipping, taxes, policy pages, and checkout test.');}catch(e){console.error('FAIL:',e.message);process.exitCode=1}}
module.exports={check,jpegDimensions};
