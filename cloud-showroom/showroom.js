'use strict';
(() => {
const el=id=>document.getElementById(id);
let rows=[],page=0,parts=[],partCache=new Map();
const department=document.createElement('select');department.setAttribute('aria-label','Department');department.id='department';el('filters').append(department);
function refreshCollections(){const current=el('collection').value,d=department.value,counts=new Map();for(const r of rows){if(!d||r.department===d)counts.set(r.collection,(counts.get(r.collection)||0)+1)}el('collection').replaceChildren(new Option('All collections',''));for(const [name,count] of [...counts].sort((a,b)=>a[0].localeCompare(b[0])))el('collection').add(new Option(name+' ('+count+')',name));if(counts.has(current))el('collection').value=current;}
function updateSidebar(){
 const host=el('sidebarCollections');if(!host)return;
 const counts=new Map();for(const r of rows)counts.set(r.collection,(counts.get(r.collection)||0)+1);
 host.replaceChildren();
 for(const [name,count] of [...counts].sort((a,b)=>a[0].localeCompare(b[0]))){
 const btn=document.createElement('button');btn.type='button';btn.setAttribute('aria-pressed',String(el('collection').value===name));const label=document.createElement('span'),badge=document.createElement('span');label.textContent=name;badge.textContent=String(count);badge.className='count';btn.append(label,badge);
 btn.onclick=()=>{department.value='';refreshCollections();el('collection').value=name;el('search').value='';page=0;render();el('catalog')?.scrollIntoView({block:'start'});};host.append(btn);
 }
}
function publicSummary(){for(const [id,n] of [['publicCount',rows.length],['publicCollections',new Set(rows.map(r=>r.collection)).size],['publicBooks',rows.filter(r=>r.department==='Books').length]]){const node=el(id);if(node)node.textContent=String(n)}}
if(el('sidebarAll'))el('sidebarAll').onclick=()=>{department.value='';refreshCollections();el('collection').value='';el('search').value='';page=0;render()};
const jpeg=/^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/;
function validMeta(p){return p&&typeof p.title==='string'&&p.title.length>0&&p.title.length<=160&&typeof p.collection==='string'&&p.collection.length<=120&&typeof p.department==='string'&&p.department.length<=60&&(p.price===undefined||typeof p.price==='string'&&p.price.length<=80);}
function valid(p){
 return p && typeof p.title==='string' && p.title.length>0 && p.title.length<=160 &&
 typeof p.collection==='string' && p.collection.length<=120 &&
 typeof p.department==='string' && p.department.length<=60 &&
 typeof p.image==='string' && p.image.length<=400023 && jpeg.test(p.image) &&
 (p.price===undefined || typeof p.price==='string' && p.price.length<=80);
}
function displayLogo(id,src){
 const img=el(id);if(!img)return;img.hidden=true;img.removeAttribute('src');
 if(typeof src==='string'&&src.length<=600000&&/^data:image\/(?:png|webp);base64,[A-Za-z0-9+/=]+$/.test(src)){img.onload=()=>{img.hidden=false};img.onerror=()=>{img.hidden=true};img.src=src}
}
function loadPart(i){
 if(!partCache.has(i)){
  const promise=fetch('./'+parts[i],{cache:'force-cache'}).then(r=>{if(!r.ok)throw Error('Image section unavailable');return r.json()}).then(v=>{if(!Array.isArray(v.items)||v.items.length>20||!v.items.every(valid))throw Error('Invalid image section');return v.items});
  partCache.set(i,promise);promise.catch(()=>partCache.delete(i));
  while(partCache.size>6)partCache.delete(partCache.keys().next().value);
 }
 return partCache.get(i);
}
function attachImage(img,row){
 if(row.image){img.src=row.image;return}
 loadPart(row.part).then(items=>{let p=items[row.index];if(!p||p.title!==row.title||p.collection!==row.collection||p.department!==row.department)throw Error('Catalog item mismatch');if(img.isConnected)img.src=p.image}).catch(()=>{img.alt=row.title+' — preview unavailable'});
}
function render(){
 const q=el('search').value.trim().toLowerCase(),c=el('collection').value;
 const list=rows.filter(r=>(!department.value||r.department===department.value)&&(!c||r.collection===c)&&(!q||(r.title+' '+r.collection+' '+r.department).toLowerCase().includes(q)));
 const max=Math.max(1,Math.ceil(list.length/24));page=Math.min(page,max-1);
 updateSidebar();el('grid').replaceChildren();
 for(const r of list.slice(page*24,(page+1)*24)){
  const tile=document.createElement('article');tile.className='tile';
  const img=document.createElement('img');img.alt=r.title+' — protected preview';img.loading='lazy';img.decoding='async';
  const details=document.createElement('div'),title=document.createElement('strong'),sub=document.createElement('small');title.textContent=r.title;sub.textContent=r.collection+' · '+r.department;details.append(title,sub);
  if(r.price){const price=document.createElement('span');price.className='price';price.textContent=r.price;details.append(price)}
  tile.append(img,details);el('grid').append(tile);attachImage(img,r);
 }
 el('status').textContent=rows.length?(list.length?list.length+' products · browse only':'No matching products. Try another search or collection.'):'The showroom is ready. Product previews have not been published yet.';
 el('page').textContent=(page+1)+' / '+max;el('prev').disabled=page===0;el('next').disabled=page>=max-1;el('pages').hidden=max<=1;
}
department.onchange=()=>{refreshCollections();page=0;render()};el('search').oninput=el('collection').onchange=()=>{page=0;render()};el('prev').onclick=()=>{page--;render()};el('next').onclick=()=>{page++;render()};
fetch('./catalog.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error('Catalog unavailable');return r.json()}).then(v=>{
 if(v.format!==1||v.mode!=='browse-only'||!Array.isArray(v.items)||v.items.length>500)throw Error('Invalid catalog');
 if(Array.isArray(v.parts)){
  if(v.parts.length>100||!v.parts.every(p=>typeof p==='string'&&/^catalog-parts\/[a-f0-9]{8}-[0-9]{2}\.json$/.test(p))||!v.items.every(p=>validMeta(p)&&Number.isInteger(p.part)&&p.part>=0&&p.part<v.parts.length&&Number.isInteger(p.index)&&p.index>=0&&p.index<20))throw Error('Invalid catalog index');
  parts=v.parts.slice();rows=v.items.map(p=>({title:p.title,collection:p.collection,department:p.department,part:p.part,index:p.index,price:p.price||''}));
 }else{
  if(!v.items.every(valid))throw Error('Invalid catalog');
  rows=v.items.map(p=>({title:p.title,collection:p.collection,department:p.department,image:p.image,price:p.price||''}));
 }
 department.replaceChildren(new Option('All departments',''));for(const d of [...new Set(rows.map(r=>r.department))].sort())department.add(new Option(d,d));refreshCollections();department.hidden=department.options.length<=2;
 displayLogo('companyLogo',v.logos?.vitovision);displayLogo('roarLogo',v.logos?.littleroar);el('filters').hidden=!rows.length;publicSummary();render();
}).catch(()=>{el('status').textContent='The catalog is currently unavailable. Please visit again later.'});
})();