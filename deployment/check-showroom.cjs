'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const root=path.resolve(__dirname,'../cloud-showroom');
const script=fs.readFileSync(path.join(root,'showroom.js'),'utf8');
new vm.Script(script);
const catalog=JSON.parse(fs.readFileSync(path.join(root,'catalog.json'),'utf8'));
assert.equal(catalog.mode,'browse-only');
const ids=new Set();
const placements=new Set(['unassigned','left-chest','right-chest','center-chest','full-front','full-back','sleeve']);
const designIds=new Set(catalog.items.map(p=>p.designId));
assert.equal(designIds.size,catalog.items.length);
for(const p of catalog.items){assert.match(p.designId,/^VC-[0-9]{3,}$/);assert(placements.has(p.printPlacement));assert(Array.isArray(p.printPlacements)&&p.printPlacements.every(v=>v!=='unassigned'&&placements.has(v))&&new Set(p.printPlacements).size===p.printPlacements.length);assert.equal(p.printPlacement,p.printPlacements[0]||'unassigned');assert.equal(typeof p.placementPreviewVerified,'boolean');if(p.matchingDesignId!==null){const m=catalog.items.find(x=>x.designId===p.matchingDesignId);assert(m&&m!==p&&m.collection===p.collection&&m.matchingDesignId===p.designId);const front=x=>['left-chest','right-chest','center-chest','full-front'].includes(x);assert(p.printPlacements.some(a=>m.printPlacements.some(b=>(front(a)&&b==='full-back')||(front(b)&&a==='full-back'))));}}
for(const [i,file] of catalog.parts.entries()){
 assert.match(file,/^catalog-parts\/[a-f0-9]{8}-[0-9]{2,3}\.json$/);
 const entries=JSON.parse(fs.readFileSync(path.join(root,file),'utf8')).items;
 assert(entries.length<=20);
 for(const [index,entry] of entries.entries()){
  const meta=catalog.items.find(p=>p.part===i&&p.index===index);
  assert(meta,'Unreferenced image');
  for(const key of ['title','collection','department'])assert.equal(entry[key],meta[key]);
  assert.match(entry.image,/^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/);
  assert(entry.image.length<=400023);
  const bytes=Buffer.from(entry.image.slice(23),'base64');
  assert(bytes[0]===255&&bytes[1]===216&&bytes.at(-2)===255&&bytes.at(-1)===217,'Invalid JPEG framing');
  ids.add(i+':'+index);
 }
}
assert.equal(ids.size,catalog.items.length);
let fittedSets=0,fittedImages=0;
for(const p of catalog.items){
 for(const [place,file] of Object.entries(p.placementAssets||{})){
  assert(p.printPlacements.includes(place));assert.match(file,/^placement-parts\/VC-[0-9]{3,}-(?:left-chest|right-chest|center-chest|full-front|full-back|sleeve)-[a-f0-9]{16}\.json$/);
  const bytes=fs.readFileSync(path.join(root,file));assert.equal(require('node:crypto').createHash('sha256').update(bytes).digest('hex').slice(0,16),file.match(/([a-f0-9]{16})\.json$/)[1]);
  const data=JSON.parse(bytes);for(const k of ['designId','title','collection'])assert.equal(data[k],p[k]);assert.equal(data.placement,place);
  assert.equal(Object.keys(data.previews).length,12);
  for(const jpeg of Object.values(data.previews)){assert.match(jpeg,/^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/);const b=Buffer.from(jpeg.slice(23),'base64');assert(b[0]===255&&b[1]===216&&b.at(-2)===255&&b.at(-1)===217);fittedImages++}
  fittedSets++;
 }
 assert.equal(p.placementPreviewVerified,!!p.printPlacements.length&&p.printPlacements.every(place=>!!p.placementAssets?.[place]));
}
assert(fittedSets>=29&&fittedImages===fittedSets*12);
console.log('PASS: '+fittedSets+' fitted placement sets and '+fittedImages+' protected garment previews with exact content hashes.');

assert(catalog.items.every(p=>Array.isArray(p.collectionPath)&&p.collectionPath[0]===p.collection));
assert.equal(catalog.items.filter(p=>p.collectionPath[0]==='Idren Love'&&p.collectionPath[1]==='Egyptian').length,16);
class Element{
 constructor(){this.children=[];this.value='';this.hidden=false;this.isConnected=true;this.disabled=false;this.textContent='';}
 append(...v){this.children.push(...v)}
 add(v){this.append(v)}
 replaceChildren(...v){this.children=v;this.value=v[0]?.value||''}
 setAttribute(){}
 removeAttribute(k){delete this[k]}
 get options(){return this.children}
}
async function exercise(data){
 const nodes=Object.fromEntries(['filters','collection','search','printPlacementFilter','grid','status','page','prev','next','pages','companyLogo','roarLogo'].map(k=>[k,new Element()]));
 const fetch=async url=>({ok:true,json:async()=>url==='./catalog.json'?data:JSON.parse(fs.readFileSync(path.join(root,url),'utf8'))});
 const document={getElementById:k=>nodes[k],createElement:()=>new Element()};
 function Option(text,value){this.text=text;this.value=value}
 vm.runInNewContext(script,{document,fetch,Option});
 await new Promise(r=>setImmediate(r));
 const dept=nodes.filters.children[0];
 assert.equal(nodes.grid.children.length,Math.min(24,data.items.length));
 assert.equal(dept.hidden,new Set(data.items.map(p=>p.department)).size<=1);
 nodes.printPlacementFilter.value='left-chest';nodes.printPlacementFilter.onchange();assert.equal(nodes.grid.children.length,Math.min(24,data.items.filter(p=>Array.isArray(p.printPlacements)?p.printPlacements.includes('left-chest'):p.printPlacement==='left-chest').length));
 nodes.printPlacementFilter.value='';nodes.printPlacementFilter.onchange();
 const first=data.items[0].collection;
 nodes.collection.value=first;nodes.collection.onchange();
 assert.equal(nodes.grid.children.length,Math.min(24,data.items.filter(p=>p.collection===first).length));
 nodes.search.value='no-match-57ed0';nodes.search.oninput();
 assert.equal(nodes.grid.children.length,0);
 assert.match(nodes.status.textContent,/No matching/);
 nodes.search.value='';nodes.collection.value='';nodes.search.oninput();
 if(data.items.length>24){nodes.next.onclick();assert.match(nodes.page.textContent,/^2 \/ /);nodes.prev.onclick();}
 if(!dept.hidden){dept.value='Books';dept.onchange();assert.equal(nodes.grid.children.length,1);assert.equal(nodes.collection.options.length,2);}
 await new Promise(r=>setImmediate(r));
}
(async()=>{await exercise(catalog);await exercise({format:1,mode:'browse-only',items:[{title:'Example apparel',collection:'Apparel test',department:'Apparel',printPlacement:'left-chest',image:'data:image/jpeg;base64,AA=='},{title:'Example book',collection:'Book test',department:'Books',image:'data:image/jpeg;base64,AA=='}]});console.log('PASS: syntax, catalog references, JPEG framing, pagination, search and department filtering (simulated DOM).');})().catch(e=>{console.error(e);process.exitCode=1});
