'use strict';
(() => {
const el=id=>document.getElementById(id);
let rows=[],page=0;
const jpeg=/^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/;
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
function render(){
 const q=el('search').value.trim().toLowerCase(),c=el('collection').value;
 const list=rows.filter(r=>(!c||r.collection===c)&&(!q||(r.title+' '+r.collection+' '+r.department).toLowerCase().includes(q)));
 const max=Math.max(1,Math.ceil(list.length/24));page=Math.min(page,max-1);
 el('grid').replaceChildren();
 for(const r of list.slice(page*24,(page+1)*24)){
  const tile=document.createElement('article');tile.className='tile';
  const img=document.createElement('img');img.alt=r.title+' — protected preview';img.loading='lazy';img.decoding='async';img.src=r.image;
  const details=document.createElement('div'),title=document.createElement('strong'),sub=document.createElement('small');title.textContent=r.title;sub.textContent=r.collection+' · '+r.department;details.append(title,sub);
  if(r.price){const price=document.createElement('span');price.className='price';price.textContent=r.price;details.append(price)}
  tile.append(img,details);el('grid').append(tile);
 }
 el('status').textContent=rows.length?list.length+' products · browse only':'The showroom is ready. Product previews have not been published yet.';
 el('page').textContent=(page+1)+' / '+max;el('prev').disabled=page===0;el('next').disabled=page>=max-1;el('pages').hidden=max<=1;
}
el('search').oninput=el('collection').onchange=()=>{page=0;render()};el('prev').onclick=()=>{page--;render()};el('next').onclick=()=>{page++;render()};
fetch('./catalog.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error('Catalog unavailable');return r.json()}).then(v=>{
 if(v.format!==1||v.mode!=='browse-only'||!Array.isArray(v.items)||v.items.length>500||!v.items.every(valid))throw Error('Invalid catalog');
 rows=v.items.map(p=>({title:p.title,collection:p.collection,department:p.department,image:p.image,price:p.price||''}));
 for(const c of [...new Set(rows.map(r=>r.collection))].sort())el('collection').add(new Option(c,c));
 displayLogo('companyLogo',v.logos?.vitovision);displayLogo('roarLogo',v.logos?.littleroar);el('filters').hidden=!rows.length;render();
}).catch(()=>{el('status').textContent='The catalog is currently unavailable. Please visit again later.'});
})();