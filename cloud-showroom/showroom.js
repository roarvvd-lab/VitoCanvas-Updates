'use strict';
(() => {
const el=id=>document.getElementById(id);
const shareDialog=el('shareDialog');
if(shareDialog){
 el('shareQr').onclick=()=>{el('shareStatus').textContent='';shareDialog.showModal()};
 el('closeShareQr').onclick=()=>shareDialog.close();
 el('copyShareUrl').onclick=async()=>{try{await navigator.clipboard.writeText(el('shareUrl').href);el('shareStatus').textContent='Showroom link copied.'}catch{el('shareStatus').textContent='Copy the visible showroom link above.'}};
}
let rows=[],page=0,parts=[],partCache=new Map();
const printPlacements={'unassigned':'Placement not yet assigned','left-chest':'Left chest','right-chest':'Right chest','center-chest':'Center chest','full-front':'Full front','full-back':'Full back','sleeve':'Sleeve'};
const placementsOf=p=>Array.isArray(p.printPlacements)?[...new Set(p.printPlacements.filter(v=>v!=='unassigned'&&Object.hasOwn(printPlacements,v)))]:Object.hasOwn(printPlacements,p.printPlacement)&&p.printPlacement!=='unassigned'?[p.printPlacement]:[];
const placementOf=p=>placementsOf(p)[0]||'unassigned';
const placementFilter=()=>el('printPlacementFilter')?.value||'';
const placementMatches=p=>!placementFilter()||(placementFilter()==='unassigned'?!placementsOf(p).length:placementsOf(p).includes(placementFilter()));
const assetPath=(p,v)=>{const a=p.placementAssets?.[v];return typeof a==='string'&&/^placement-parts\/VC-[0-9]{3,}-(?:left-chest|right-chest|center-chest|full-front|full-back|sleeve)-[a-f0-9]{16}\.json$/.test(a)&&a.startsWith('placement-parts/'+p.designId+'-'+v+'-')?a:''};
const preferredPlacement=p=>placementsOf(p).includes(placementFilter())?placementFilter():placementsOf(p)[0]||'';
const placementMeta=p=>({placementAssets:Object.fromEntries(placementsOf(p).filter(v=>assetPath(p,v)).map(v=>[v,assetPath(p,v)])),designId:typeof p.designId==='string'?p.designId:'',printPlacement:placementOf(p),printPlacements:placementsOf(p),matchingDesignId:typeof p.matchingDesignId==='string'?p.matchingDesignId:null,placementPreviewVerified:p.placementPreviewVerified===true});

// Native selects remain the source of truth; the accessible dialog provides a richer visual picker.
let activePicker=null;
const pickerLabels={collection:'Collection',printPlacementFilter:'Print placement',department:'Department'};
const pickerGlyph={collection:'▦',printPlacementFilter:'◈',department:'▤'};
const pickerButtons=new Map();
function syncFilterPickers(){
 for(const [id,button] of pickerButtons){const select=el(id);button.hidden=!!select.hidden;const opt=select.options[select.selectedIndex];button.querySelector('.picker-value').textContent=opt?.textContent?.trim()||pickerLabels[id];button.classList.toggle('has-selection',!!select.value);}
}
function drawFilterOptions(){
 const host=el('filterPickerOptions');if(!host||!activePicker)return;
 const query=el('filterPickerSearch').value.trim().toLowerCase();host.replaceChildren();
 for(const option of Array.from(activePicker.options)){
  if(!option.textContent.toLowerCase().includes(query))continue;
  const button=document.createElement('button');button.type='button';button.className='filter-option';button.setAttribute('aria-pressed',String(option.value===activePicker.value));const name=document.createElement('span');name.textContent=option.textContent.trim();const mark=document.createElement('span');mark.className='filter-check';mark.textContent=option.value===activePicker.value?'✓':'›';button.append(name,mark);
  button.onclick=()=>{const select=activePicker;select.value=option.value;el('filterPicker').close();select.dispatchEvent(new Event('change',{bubbles:true}));syncFilterPickers()};host.append(button);
 }
 if(!host.children.length){const empty=document.createElement('p');empty.textContent='No matching options.';host.append(empty)}
}
function initFilterPickers(){
 if(!el('filterPicker')||!el('homeView'))return;
 for(const [id,title] of Object.entries(pickerLabels)){
  const select=el(id);if(!select)continue;const button=document.createElement('button');button.type='button';button.className='premium-picker';button.setAttribute('aria-haspopup','dialog');button.setAttribute('aria-label','Choose '+title.toLowerCase());button.innerHTML='<span class="picker-icon" aria-hidden="true">'+pickerGlyph[id]+'</span><span class="picker-copy"><small>'+title+'</small><strong class="picker-value"></strong></span><span class="picker-arrow" aria-hidden="true">⌄</span>';
  select.classList.add('picker-native');select.setAttribute('tabindex','-1');select.setAttribute('aria-hidden','true');select.after(button);pickerButtons.set(id,button);
  button.onclick=()=>{activePicker=select;el('filterPickerTitle').textContent=title;el('filterPickerSearch').value='';drawFilterOptions();el('filterPicker').showModal()};
 }
 el('filterPickerSearch').oninput=drawFilterOptions;el('closeFilterPicker').onclick=()=>el('filterPicker').close();el('filterPicker').addEventListener('close',()=>{const b=activePicker&&pickerButtons.get(activePicker.id);activePicker=null;b?.focus({preventScroll:true})});syncFilterPickers();
}
let activeView='home',previewOpen=false,lastPreviewTrigger=null;
const viewHashes={home:'#home',catalog:'#catalog',books:'#bookSpotlight',studio:'#studioStory',accessories:'#accessories',prints:'#prints',brands:'#brands',selected:'#selected'};
function closePreview(){
 previewOpen=false;const panel=el('publicInspector');if(panel){panel.classList.remove('preview-open');panel.removeAttribute('role');panel.removeAttribute('aria-modal');panel.removeAttribute('aria-labelledby')}
 if(el('previewBackdrop'))el('previewBackdrop').hidden=true;
 if(document.body)document.body.classList.remove('preview-lock');
 if(el('homeView'))for(const node of document.querySelectorAll('header,#catalog,.mobile-nav,.public-footer'))node.inert=false;
 if(lastPreviewTrigger?.isConnected)lastPreviewTrigger.focus({preventScroll:true});lastPreviewTrigger=null;
}
function showPreview(){
 if(activeView!=='catalog'||!window.matchMedia('(max-width:1049px)').matches)return;
 const panel=el('publicInspector');if(!panel)return;
 if(!previewOpen)lastPreviewTrigger=document.activeElement;previewOpen=true;panel.classList.add('preview-open');panel.setAttribute('role','dialog');panel.setAttribute('aria-modal','true');panel.setAttribute('aria-labelledby','previewTitle');
 el('previewBackdrop').hidden=false;document.body.classList.add('preview-lock');for(const node of document.querySelectorAll('header,#catalog,.mobile-nav,.public-footer'))node.inert=true;el('closePreview').focus({preventScroll:true});
}
function navigate(view,{history=true,scroll=true}={}){
 if(!el('homeView')||!Object.hasOwn(viewHashes,view))return;
 if(view!==activeView)closePreview();activeView=view;
 for(const node of document.querySelectorAll('[data-destination]'))node.hidden=node.dataset.destination!==view;
 for(const link of document.querySelectorAll('[data-view]')){if(link.dataset.view===view)link.setAttribute('aria-current','page');else link.removeAttribute('aria-current')}
 if(history&&location.hash!==viewHashes[view])window.history.pushState({view},'',viewHashes[view]);
 if(scroll)window.scrollTo({top:0,behavior:'instant'});
}
function initNavigation(){
 if(!el('homeView'))return;
 for(const link of document.querySelectorAll('[data-view]'))link.addEventListener('click',event=>{event.preventDefault();navigate(link.dataset.view)});
 for(const link of document.querySelectorAll('a[href="#studioStory"]:not([data-view]),a[href="#bookSpotlight"]:not([data-view])'))link.addEventListener('click',event=>{event.preventDefault();navigate(link.getAttribute('href')==='#studioStory'?'studio':'books')});
 el('mobileShare').onclick=()=>el('shareQr').click();
 el('closePreview').onclick=closePreview;el('previewBackdrop').onclick=closePreview;
 document.addEventListener('keydown',event=>{if(event.key==='Escape'&&previewOpen)closePreview();if(event.key==='Tab'&&previewOpen){const focusable=[...el('publicInspector').querySelectorAll('button:not([disabled])')].filter(b=>b.getClientRects().length);const first=focusable[0],last=focusable.at(-1);if(event.shiftKey&&document.activeElement===first){event.preventDefault();last?.focus()}else if(!event.shiftKey&&document.activeElement===last){event.preventDefault();first?.focus()}}});
 const mq=window.matchMedia('(max-width:1049px)');mq.addEventListener('change',event=>{if(!event.matches)closePreview()});
 const restore=()=>navigate(Object.keys(viewHashes).find(v=>viewHashes[v]===location.hash)||'home',{history:false});
 window.addEventListener('popstate',restore);window.addEventListener('hashchange',restore);restore();
 el('browseAllQuick').onclick=()=>{chooseFolder([]);setFoldersVisible(false);el('filters').scrollIntoView({block:'start'})};
 el('showFolders').onclick=()=>{setFoldersVisible(true);window.scrollTo({top:0,behavior:'instant'})};el('viewCollectionDesigns').onclick=()=>{setFoldersVisible(false);window.scrollTo({top:0,behavior:'instant'})};el('parentFolderQuick').onclick=()=>chooseFolder(getSelectedPath().slice(0,-1));
}
let foldersVisible=true;
function setFoldersVisible(visible){
 foldersVisible=visible;const panel=el('collectionShowcase'),button=el('showFolders');if(panel)panel.hidden=!visible;
 if(button){button.setAttribute('aria-expanded',String(visible));button.setAttribute('aria-pressed',String(visible))}if(el('viewCollectionDesigns'))el('viewCollectionDesigns').setAttribute('aria-pressed',String(!visible));if(el('designResults'))el('designResults').hidden=visible;if(el('catalogView'))el('catalogView').classList.toggle('folder-mode',visible);
}

const department=document.createElement('select');department.setAttribute('aria-label','Department');department.id='department';el('filters').append(department);
// Keep the brand as the stable product identity and store nested public folder names separately.
const expandedFolders=new Set(['Idren Love','Gamer Lyfe']);
function collectionPath(p){
 const v=p.collectionPath;
 return Array.isArray(v)&&v.length>=1&&v.length<=10&&v[0]===p.collection&&v.every(x=>typeof x==='string'&&x.trim()===x&&x.length>0&&x.length<=120&&!/[\\/]/.test(x)&&x!=='.'&&x!=='..')?v.slice():[p.collection];
}
const pathKey=p=>p.length===1?p[0]:'path:'+JSON.stringify(p);
const prefixMatch=(path,prefix)=>prefix.every((v,i)=>path[i]===v);
function makeTree(source){
 const root={children:new Map()};
 for(const row of source){
  const path=collectionPath(row);
  let parent=root;
  for(let i=0;i<path.length;i++){
   const name=path[i];
   if(!parent.children.has(name))parent.children.set(name,{name,path:path.slice(0,i+1),count:0,children:new Map()});
   parent=parent.children.get(name);parent.count++;
  }
 }
 return root;
}
const sortedChildren=n=>[...n.children.values()].sort((a,b)=>a.name.localeCompare(b.name));
function flattenTree(root){const out=[];function visit(n){for(const child of sortedChildren(n)){out.push(child);visit(child)}}visit(root);return out}
function getSelectedPath(){
 const value=el('collection').value;if(!value)return [];
 if(value.startsWith('path:')){try{const p=JSON.parse(value.slice(5));return Array.isArray(p)?p:[]}catch{return []}}
 return [value];
}
function refreshCollections(){
 const current=el('collection').value,d=department.value;
 const nodes=flattenTree(makeTree(rows.filter(r=>!d||r.department===d)));
 el('collection').replaceChildren(new Option('All collections',''));
 for(const n of nodes)el('collection').add(new Option('  '.repeat(n.path.length-1)+n.name+' ('+n.count+')',pathKey(n.path)));
 if(nodes.some(n=>pathKey(n.path)===current))el('collection').value=current;
}
function chooseFolder(path){
 department.value='';if(el('printPlacementFilter'))el('printPlacementFilter').value='';refreshCollections();el('collection').value=path.length?pathKey(path):'';el('search').value='';
 for(let i=1;i<path.length;i++)expandedFolders.add(pathKey(path.slice(0,i)));
 page=0;setFoldersVisible(!path.length||rows.some(r=>prefixMatch(collectionPath(r),path)&&collectionPath(r).length>path.length));navigate('catalog');render();
}
function updateSidebar(){
 const host=el('sidebarCollections');if(!host)return;
 const selected=getSelectedPath();
 for(let i=1;i<selected.length;i++)expandedFolders.add(pathKey(selected.slice(0,i)));
 host.replaceChildren();
 function draw(parent,container){
  for(const node of sortedChildren(parent)){
   const key=pathKey(node.path),group=document.createElement('div'),line=document.createElement('div');
   group.className='collection-node';line.className='collection-line';
   if(node.children.size){
    const toggle=document.createElement('button');toggle.type='button';toggle.className='folder-toggle';toggle.textContent=expandedFolders.has(key)?'▾':'▸';
    toggle.setAttribute('aria-label',(expandedFolders.has(key)?'Collapse ':'Expand ')+node.path.join(' / '));toggle.setAttribute('aria-expanded',String(expandedFolders.has(key)));
    toggle.onclick=()=>{if(expandedFolders.has(key))expandedFolders.delete(key);else expandedFolders.add(key);updateSidebar()};line.append(toggle);
   }
   const btn=document.createElement('button');btn.type='button';btn.className='folder-select';btn.dataset.collectionKey=key;btn.setAttribute('aria-pressed',String(key===el('collection').value));
   const label=document.createElement('span'),badge=document.createElement('span');label.textContent=node.name;badge.textContent=String(node.count);badge.className='count';btn.append(label,badge);btn.onclick=()=>{if(node.children.size)expandedFolders.add(key);chooseFolder(node.path)};
   line.append(btn);group.append(line);
   if(node.children.size&&expandedFolders.has(key)){const child=document.createElement('div');child.className='collection-children';draw(node,child);group.append(child)}
   container.append(group);
  }
 }
 draw(makeTree(rows),host);
}
function publicSummary(){for(const [id,n] of [['publicCount',rows.length],['publicCollections',new Set(rows.map(r=>r.collection)).size],['publicBooks',rows.filter(r=>r.department==='Books').length]]){const node=el(id);if(node)node.textContent=String(n)}}
if(el('sidebarAll'))el('sidebarAll').onclick=()=>{department.value='';if(el('printPlacementFilter'))el('printPlacementFilter').value='';refreshCollections();el('collection').value='';el('search').value='';page=0;setFoldersVisible(false);render()};
let inspected=null,inspectedKey='',inspectionTicket=0,previewMode='art',previewColor='',catalogMode='mock';
const rowKey=r=>r.part!==undefined?`${r.part}:${r.index}`:r.collection+'|'+r.title;
function setCatalogMode(mode){catalogMode=mode;el('catalogMock')?.setAttribute('aria-pressed',String(mode==='mock'));el('catalogArt')?.setAttribute('aria-pressed',String(mode==='art'));render()}
if(el('catalogMock'))el('catalogMock').onclick=()=>setCatalogMode('mock');if(el('catalogArt'))el('catalogArt').onclick=()=>setCatalogMode('art');
const palette=[['Black','#17181c'],['White','#f4f3ed'],['Silver','#8b8d91'],['Charcoal','#414248'],['Red','#ba2634'],['Burgundy','#74283e'],['Blue','#2456b1'],['Navy','#25334d'],['Green','#265740'],['Purple','#633a82'],['Tan','#c3a88b'],['Gold','#d8a52a']];
function validPreview(src){return typeof src==='string'&&src.length<=400023&&jpeg.test(src)}
async function inspect(row,fromCard=false,selectedColor=''){
 if(!el('publicInspector'))return;if(fromCard&&el('homeView')){setFoldersVisible(false);navigate('catalog',{scroll:false});showPreview()}const ticket=++inspectionTicket;inspected=null;placementTicket++;inspectorRow=row;inspectorPlacement=preferredPlacement(row);inspectorFitted=null;drawPlacementOptions();
 el('inspectorName').textContent=row.title;el('inspectorInfo').textContent=collectionPath(row).join(' / ')+' · '+row.department;el('inspectorNote').textContent='Loading protected preview…';el('inspectorImage').hidden=true;el('inspectorViews').hidden=true;el('inspectorColors').hidden=true;const placementLabel=el('inspectorPlacement'),matchButton=el('matchingArtwork');if(placementLabel){placementLabel.hidden=row.department!=='Apparel';placementLabel.textContent=(placementsOf(row).map(v=>printPlacements[v]).join(' • ')||printPlacements.unassigned)+(placementsOf(row).length&&!row.placementPreviewVerified?' · available placements; mockups not yet updated':'')}if(matchButton){const match=rows.find(p=>p.designId===row.matchingDesignId&&p.matchingDesignId===row.designId&&p.collection===row.collection&&p!==row);matchButton.hidden=!match;matchButton.onclick=match?()=>{chooseFolder(collectionPath(match));setFoldersVisible(false);inspect(match,true)}:null}
 try{const item=row.image?row:(await loadPart(row.part))[row.index];if(ticket!==inspectionTicket)return;if(!item||item.title!==row.title||item.collection!==row.collection||item.department!==row.department)throw Error('Catalog item mismatch');inspected=item;inspectedKey=rowKey(row);previewMode=palette.some(([,c])=>validPreview(item.previews?.[c]))?catalogMode:'art';previewColor=selectedColor;drawInspector();if(inspectorPlacement&&assetPath(row,inspectorPlacement)&&previewMode==='mock')choosePrintPosition(inspectorPlacement);if(fromCard&&!el('homeView')&&typeof matchMedia==='function'&&matchMedia('(max-width:1049px)').matches)el('publicInspector').scrollIntoView({block:'start'});}catch{if(ticket===inspectionTicket)el('inspectorNote').textContent='Preview unavailable.'}
}
function drawInspector(){
 if(!inspected)return;const item=inspected,activePreviews=inspectorFitted||item.previews,variants=palette.filter(([,c])=>validPreview(activePreviews?.[c]));drawPlacementOptions();const hasMock=variants.length>0;
 const art=validPreview(item.art)?item.art:item.image;
 if(!hasMock)previewMode='art';if(!variants.some(([,c])=>c===previewColor))previewColor=variants[0]?.[1]||'';
 const image=el('inspectorImage');image.src=previewMode==='mock'?activePreviews[previewColor]:art;image.alt=item.title+' · protected '+(previewMode==='mock'?'mockup':'preview');image.hidden=false;
 el('inspectorViews').hidden=!hasMock;el('viewArt').setAttribute('aria-pressed',String(previewMode==='art'));el('viewMock').setAttribute('aria-pressed',String(previewMode==='mock'));
 const colors=el('inspectorColors');colors.replaceChildren();colors.hidden=previewMode!=='mock';for(const [name,c] of variants){const b=document.createElement('button');b.type='button';b.className='swatch'+(c===previewColor?' selected':'');b.style.backgroundColor=c;b.title=name;b.setAttribute('aria-label',name);b.setAttribute('aria-pressed',String(c===previewColor));b.onclick=()=>{previewColor=c;drawInspector()};colors.append(b)}
 el('inspectorNote').textContent=previewMode==='mock'&&inspectorPlacement?(inspectorFitted?printPlacements[inspectorPlacement]+' · fitted protected mockup':printPlacements[inspectorPlacement]+' · corrected mockup not published; showing existing preview'):hasMock?'Protected merchandise preview · '+(previewMode==='mock'?(variants.find(([,c])=>c===previewColor)?.[0]||''):'Artwork'):'Protected catalog preview · additional garment views have not been published.';
}
if(el('viewArt'))el('viewArt').onclick=()=>{previewMode='art';drawInspector()};if(el('viewMock'))el('viewMock').onclick=()=>{previewMode='mock';drawInspector()};
if(el('topAll'))el('topAll').onclick=()=>{if(!el('homeView'))el('sidebarAll')?.onclick()};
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
 const img=el(id);if(!img)return;
 const approvedPaths={companyLogo:'./brand/vitovision-approved.webp',companySidebarLogo:'./brand/vitovision-approved.webp',roarLogo:'./brand/little-roar-approved.webp'};
 img.hidden=true;
 img.onload=()=>{img.hidden=false;if(id==='companySidebarLogo'&&el('companyWordmark'))el('companyWordmark').hidden=true};
 img.onerror=()=>{if(img.dataset.brandFallback!=='1'&&typeof src==='string'&&src.length<=600000&&/^data:image\/(?:png|webp);base64,[A-Za-z0-9+/=]+$/.test(src)){img.dataset.brandFallback='1';img.src=src;return}img.hidden=true;if(id==='companySidebarLogo'&&el('companyWordmark'))el('companyWordmark').hidden=false};
 if(approvedPaths[id])img.src=approvedPaths[id];else if(typeof src==='string'&&src.length<=600000&&/^data:image\/(?:png|webp);base64,[A-Za-z0-9+/=]+$/.test(src))img.src=src;
}
const fittedCache=new Map();
async function loadFitted(row,place){
 const path=assetPath(row,place);if(!path)return null;
 if(!fittedCache.has(path)){const promise=fetch('./'+path,{cache:'force-cache'}).then(r=>{if(!r.ok)throw Error('Fitted preview unavailable');return r.json()}).then(p=>{if(p.designId!==row.designId||p.title!==row.title||p.collection!==row.collection||p.placement!==place||!palette.every(([,c])=>validPreview(p.previews?.[c])))throw Error('Fitted preview identity mismatch');return p.previews});fittedCache.set(path,promise);promise.catch(()=>fittedCache.delete(path));while(fittedCache.size>20)fittedCache.delete(fittedCache.keys().next().value)}
 return fittedCache.get(path);
}
let inspectorRow=null,inspectorPlacement='',inspectorFitted=null,placementTicket=0;
async function choosePrintPosition(place){
 const row=inspectorRow;if(!row||!placementsOf(row).includes(place))return;const revision=++placementTicket;inspectorPlacement=place;inspectorFitted=null;previewMode='mock';drawInspector();
 try{const fitted=await loadFitted(row,place);if(revision!==placementTicket||inspectorRow!==row)return;inspectorFitted=fitted;drawInspector()}catch{if(revision===placementTicket&&inspectorRow===row){inspectorFitted=null;drawInspector()}}
}
function drawPlacementOptions(){
 const host=el('placementOptions');if(!host||!inspectorRow)return;host.replaceChildren();host.hidden=!placementsOf(inspectorRow).length;
 for(const place of placementsOf(inspectorRow)){const b=document.createElement('button');b.type='button';b.textContent=printPlacements[place]+(assetPath(inspectorRow,place)?'':' · pending');b.setAttribute('aria-pressed',String(inspectorPlacement===place));b.onclick=()=>choosePrintPosition(place);host.append(b)}
}
function loadPart(i){
 if(!partCache.has(i)){
  const promise=fetch('./'+parts[i],{cache:'force-cache'}).then(r=>{if(!r.ok)throw Error('Image section unavailable');return r.json()}).then(v=>{if(!Array.isArray(v.items)||v.items.length>20||!v.items.every(valid))throw Error('Invalid image section');return v.items});
  partCache.set(i,promise);promise.catch(()=>partCache.delete(i));
  while(partCache.size>30)partCache.delete(partCache.keys().next().value);
 }
 return partCache.get(i);
}
// Department display imagery uses the same watermarked public catalog assets.
async function loadFeaturedVisual(id,title,mode){
 const img=el(id);if(!img)return;
 const row=rows.find(p=>p.title===title)||rows.find(p=>p.department==='Apparel');if(!row)return;
 try{
  const product=row.image?row:(await loadPart(row.part))[row.index];
  if(!product||product.title!==row.title||product.collection!==row.collection||product.department!==row.department)throw Error('Featured product mismatch');
  let fitted=null;if(mode==='mock'){try{fitted=await loadFitted(row,placementsOf(row)[0]||'')}catch{}}const source=mode==='mock'?(fitted?.['#17181c']||(validPreview(product.previews?.['#17181c'])?product.previews['#17181c']:product.image)):(validPreview(product.art)?product.art:product.image);
  if(!validPreview(source))throw Error('Invalid featured preview');
  img.onload=()=>{img.hidden=false};img.onerror=()=>{img.hidden=true};img.src=source;
 }catch{img.hidden=true}
}
function populateShowroomVisuals(){
 loadFeaturedVisual('featuredApparel','Glossy Heart Emblem - Ruby Green and Silver','mock');
 loadFeaturedVisual('featuredApparelSecond','Gamer Lyfe Retro Skateboarder Sunset','mock');
 loadFeaturedVisual('featuredAccessory','03 Interlocking Hearts','art');
 loadFeaturedVisual('featuredPrint','New Orleans Graffiti Skyline - Red Black and Silver','art');loadFeaturedVisual('accessoryPageArt','03 Interlocking Hearts','art');loadFeaturedVisual('printPageArt','New Orleans Graffiti Skyline - Red Black and Silver','art');
}
// Editorial features are composed exclusively from the existing protected public artwork.
function populateFlagship(){
 if(!el('heroMain'))return;
 const editions=[
  {category:'IDREN LOVE / SIGNATURE',name:'Art with identity.',art:'Glossy Heart Emblem - Ruby Green and Silver',mock:'Glossy Heart Emblem - Ruby Green and Silver'},
  {category:'GAMER LYFE / STREETWEAR',name:'Play your own game.',art:'Cyberpunk Gamer Lyfe Emblem 4',mock:'Gamer Lyfe Retro Skateboarder Sunset'},
  {category:'NEW ORLEANS / CULTURE',name:'The rhythm of a city.',art:'New Orleans Graffiti Skyline - Red Black and Silver',mock:'New Orleans Second Line Celebration'}
 ];
 const find=title=>rows.find(r=>r.title===title);
 let slide=0,revision=0,timer=null,paused=typeof matchMedia==='function'&&matchMedia('(prefers-reduced-motion: reduce)').matches;
 const read=async(row,mode)=>{
  if(!row)return null;
  const p=row.image?row:(await loadPart(row.part))[row.index];
  if(!p||p.title!==row.title||p.collection!==row.collection||p.department!==row.department)return null;
  let fitted=null;if(mode==='mock'){try{fitted=await loadFitted(row,placementsOf(row)[0]||'')}catch{}}const src=mode==='art'&&validPreview(p.art)?p.art:fitted?.['#17181c']||(validPreview(p.previews?.['#17181c'])?p.previews['#17181c']:p.image);
  return validPreview(src)?src:null;
 };
 async function show(i){
  slide=(i+editions.length)%editions.length;const id=++revision,e=editions[slide];
  try{const [a,b]=await Promise.all([read(find(e.art),'art'),read(find(e.mock),'mock')]);if(id!==revision||!a||!b)return;
   el('heroMain').src=a;el('heroMain').alt=e.art+' — protected artwork';el('heroSide').src=b;el('heroSide').alt=e.mock+' — protected garment mockup';
   el('heroEdition').textContent=String(slide+1).padStart(2,'0')+' / '+String(editions.length).padStart(2,'0');el('heroCategory').textContent=e.category;el('heroName').textContent=e.name;
  }catch{}
 }
 function resetTimer(){if(timer!==null)clearInterval(timer);timer=null;if(!paused)timer=setInterval(()=>{if(!document.hidden&&activeView==='home')show(slide+1)},9000)}
 function pauseState(){el('heroToggle').textContent=paused?'▶':'Ⅱ';el('heroToggle').setAttribute('aria-pressed',String(paused));el('heroToggle').setAttribute('aria-label',paused?'Play slideshow':'Pause slideshow');resetTimer()}
 el('heroPrev').onclick=()=>{show(slide-1);resetTimer()};el('heroNext').onclick=()=>{show(slide+1);resetTimer()};el('heroToggle').onclick=()=>{paused=!paused;pauseState()};show(0);pauseState();
 for(const [id,title,mode] of [['idrenFeatureArt','03 Interlocking Hearts','art'],['idrenFeatureShirt','Glossy Heart Emblem - Ruby Green and Silver','mock'],['gamerFeatureArt','Cyberpunk Gamer Lyfe Emblem 4','art'],['gamerFeatureShirt','Gamer Lyfe Retro Skateboarder Sunset','mock']])loadFeaturedVisual(id,title,mode);
 const host=el('homeFeatured');for(const title of ['Glossy Heart Emblem - Ruby Green and Silver','Gamer Lyfe Retro Skateboarder Sunset','01 Ankh Script Red Green','New Orleans Second Line Celebration']){
  const row=find(title);if(!row)continue;const card=document.createElement('button');card.type='button';card.className='featured-work';
  const img=document.createElement('img');img.alt=title+' — protected mockup';img.loading='lazy';
  const label=document.createElement('strong');label.textContent=title;const brand=document.createElement('small');brand.textContent=collectionPath(row).join(' / ');
  card.append(img,label,brand);host.append(card);read(row,'mock').then(src=>{if(src)img.src=src}).catch(()=>{});
  card.onclick=()=>{chooseFolder(collectionPath(row));inspect(row,true)};
 }
 for(const link of document.querySelectorAll('[data-home-browse]'))link.onclick=e=>{e.preventDefault();const name=link.dataset.homeBrowse;chooseFolder(name?[name]:[])};
}
function attachImage(img,row,details){
 async function display(p){
  const place=preferredPlacement(row);if(catalogMode==='mock'&&place&&assetPath(row,place)){try{const fitted=await loadFitted(row,place);if(fitted)p={...p,previews:fitted}}catch{}}
  if(!img.isConnected)return;
  const colors=palette.filter(([,c])=>validPreview(p.previews?.[c]));
  img.src=catalogMode==='art'&&validPreview(p.art)?p.art:(colors.length?p.previews[colors[0][1]]:p.image);
  img.alt=row.title+(colors.length&&catalogMode==='mock'?' — garment mockup':' — protected artwork');
  if(!details||!colors.length||catalogMode==='art')return;
  const swatches=document.createElement('div');swatches.className='colors compact';
  const label=document.createElement('div');label.className='card-color-label';label.textContent='Garment color: '+colors[0][0];
  let activeColor=colors[0][1];
  for(const [name,c] of colors){
   const button=document.createElement('button');button.type='button';button.className='swatch'+(c===activeColor?' selected':'');button.style.backgroundColor=c;button.title=name;button.setAttribute('aria-label',name+' garment');button.setAttribute('aria-pressed',String(c===activeColor));
   button.onclick=()=>{activeColor=c;img.src=p.previews[c];label.textContent='Garment color: '+name;for(const b of swatches.children){const active=b===button;b.setAttribute('aria-pressed',String(active));b.className='swatch'+(active?' selected':'')}if(inspectedKey===rowKey(row)){previewMode='mock';previewColor=c;drawInspector()}};
   swatches.append(button);
  }
  details.append(label,swatches);
  const media=img.parentElement;if(media)media.onclick=()=>inspect(row,true,activeColor);
 }
 if(row.image){display(row).catch(()=>{});return}
 loadPart(row.part).then(items=>{let p=items[row.index];if(!p||p.title!==row.title||p.collection!==row.collection||p.department!==row.department)throw Error('Catalog item mismatch');return display(p)}).catch(()=>{img.alt=row.title+' — preview unavailable'});
}
// Show the folder directory prominently in the catalog itself, independent of the sidebar.
let directorySignature='';
function renderCollectionDirectory(){
 const panel=el('collectionShowcase'),host=el('collectionCards');if(!panel||!host)return;
 const selected=getSelectedPath(),source=rows.filter(r=>!department.value||r.department===department.value);
 const signature=JSON.stringify([selected,department.value]);if(directorySignature===signature)return;directorySignature=signature;
 const tree=makeTree(source);let current=tree;for(const segment of selected){current=current.children.get(segment);if(!current)break;}
 panel.hidden=!source.length||!foldersVisible;host.replaceChildren();const children=current?sortedChildren(current):[];
 el('collectionShowcaseTitle').textContent=selected.length?selected.at(-1)+(children.length?' — sub-collections':' — designs'):'Explore apparel collections';
 const up=el('collectionUp');up.hidden=!selected.length;up.onclick=()=>chooseFolder(selected.slice(0,-1));
 host.hidden=!children.length;
 function preview(img,row){
  async function apply(p){if(!img.isConnected||!p||p.title!==row.title||p.collection!==row.collection||p.department!==row.department)return;let fitted=null;try{fitted=await loadFitted(row,placementsOf(row)[0]||'')}catch{}const src=fitted?.['#17181c']||(validPreview(p.previews?.['#17181c'])?p.previews['#17181c']:p.image);if(img.isConnected&&validPreview(src))img.src=src}
  if(row.image)apply(row);else loadPart(row.part).then(items=>apply(items[row.index])).catch(()=>{});
 }
 for(const child of children){
  const card=document.createElement('button');card.type='button';card.className='collection-card';card.dataset.folderKey=pathKey(child.path);
  card.setAttribute('aria-label','Browse '+child.path.join(' / ')+', '+child.count+' designs');
  const sample=source.find(r=>prefixMatch(collectionPath(r),child.path));
  const img=document.createElement('img');img.alt=sample?sample.title+' — collection preview':'';img.decoding='async';card.append(img);
  const name=document.createElement('strong');name.textContent=child.name;
  const count=document.createElement('small');count.textContent=child.count+' designs'+(child.children.size?' · '+child.children.size+' sub-collections':'');
  const arrow=document.createElement('span');arrow.className='folder-card-arrow';arrow.textContent=child.children.size?'Open collection →':'Browse designs →';
  card.append(name,count,arrow);card.onclick=()=>chooseFolder(child.path);host.append(card);if(sample)preview(img,sample);
 }
 // On the first page, expose the actual subfolder names without requiring any click.
 const shortcuts=el('collectionShortcuts');if(!shortcuts)return;shortcuts.replaceChildren();shortcuts.hidden=selected.length>0;
 if(!selected.length)for(const brand of children.filter(n=>n.children.size)){
  const group=document.createElement('div');group.className='collection-shortcut-group';
  const label=document.createElement('strong');label.textContent=brand.name+' sub-collections';group.append(label);
  const buttons=document.createElement('div');buttons.className='collection-shortcut-buttons';
  for(const child of sortedChildren(brand)){const b=document.createElement('button');b.type='button';b.dataset.folderKey=pathKey(child.path);b.textContent=child.name+' ('+child.count+')';b.onclick=()=>chooseFolder(child.path);buttons.append(b)}
  group.append(buttons);shortcuts.append(group);
 }
}
function render(){
 const q=el('search').value.trim().toLowerCase(),c=getSelectedPath();
 const list=rows.filter(r=>(!department.value||r.department===department.value)&&prefixMatch(collectionPath(r),c)&&placementMatches(r)&&(!q||(r.title+' '+collectionPath(r).join(' ')+' '+r.department).toLowerCase().includes(q)));
 const max=Math.max(1,Math.ceil(list.length/24));page=Math.min(page,max-1);
 updateSidebar();renderCollectionDirectory();syncFilterPickers();el('grid').replaceChildren();
 for(const r of list.slice(page*24,(page+1)*24)){
  const tile=document.createElement('article');tile.className='product';
  const img=document.createElement('img');img.alt=r.title+' — protected preview';img.loading='lazy';img.decoding='async';
  const details=document.createElement('div'),title=document.createElement('h3'),sub=document.createElement('small');details.className='productinfo';title.textContent=r.title;sub.textContent=collectionPath(r).join(' / ')+' · '+r.department;details.append(title,sub);if(placementsOf(r).length){const group=document.createElement('div');group.className='placement-chips';for(const v of placementsOf(r)){const label=document.createElement('span');label.className='placement-chip';label.textContent=printPlacements[v];group.append(label)}details.append(group);if(!r.placementPreviewVerified){const hint=document.createElement('small');hint.className='placement-label';hint.textContent='Intended print positions';details.append(hint)}}
  if(r.price){const price=document.createElement('span');price.className='price';price.textContent=r.price;details.append(price)}
  const media=document.createElement('button');media.type='button';media.className='media';media.setAttribute('aria-label','View '+r.title);media.onclick=()=>inspect(r,true);media.append(img);tile.append(media,details);el('grid').append(tile);attachImage(img,r,details);
 }
 if(el('publicInspector')&&list.length&&(!list.some(r=>rowKey(r)===inspectedKey)||!inspected)&&inspectionTicket===0)inspect(list[0]);
 if(el('collectionTrail'))el('collectionTrail').textContent=c.length?['Apparel',...c].join(' / '):'All collections';if(el('parentFolderQuick'))el('parentFolderQuick').hidden=!c.length;
 el('status').textContent=rows.length?(list.length?list.length+' products · browse only':'No matching products. Try another search or collection.'):'The showroom is ready. Product previews have not been published yet.';
 el('page').textContent=(page+1)+' / '+max;el('prev').disabled=page===0;el('next').disabled=page>=max-1;el('pages').hidden=max<=1;
}
if(el('printPlacementFilter'))el('printPlacementFilter').onchange=()=>{page=0;setFoldersVisible(false);render()};department.onchange=()=>{refreshCollections();page=0;render()};el('search').oninput=()=>{page=0;if(el('search').value.trim())setFoldersVisible(false);render()};el('collection').onchange=()=>{page=0;const path=getSelectedPath();setFoldersVisible(!path.length||rows.some(r=>prefixMatch(collectionPath(r),path)&&collectionPath(r).length>path.length));render()};el('prev').onclick=()=>{page--;render();if(el('homeView'))el('filters').scrollIntoView({block:'start'})};el('next').onclick=()=>{page++;render();if(el('homeView'))el('filters').scrollIntoView({block:'start'})};
fetch('./catalog.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error('Catalog unavailable');return r.json()}).then(v=>{
 if(v.format!==1||v.mode!=='browse-only'||!Array.isArray(v.items)||v.items.length>500)throw Error('Invalid catalog');
 if(Array.isArray(v.parts)){
  if(v.parts.length>500||!v.parts.every(p=>typeof p==='string'&&/^catalog-parts\/[a-f0-9]{8}-[0-9]{2,3}\.json$/.test(p))||!v.items.every(p=>validMeta(p)&&Number.isInteger(p.part)&&p.part>=0&&p.part<v.parts.length&&Number.isInteger(p.index)&&p.index>=0&&p.index<20))throw Error('Invalid catalog index');
  parts=v.parts.slice();rows=v.items.map(p=>({title:p.title,collection:p.collection,collectionPath:collectionPath(p),...placementMeta(p),department:p.department,part:p.part,index:p.index,price:p.price||''}));
 }else{
  if(!v.items.every(valid))throw Error('Invalid catalog');
  rows=v.items.map(p=>({title:p.title,collection:p.collection,collectionPath:collectionPath(p),...placementMeta(p),department:p.department,image:p.image,price:p.price||''}));
 }
 department.replaceChildren(new Option('All departments',''));for(const d of [...new Set(rows.map(r=>r.department))].sort())department.add(new Option(d,d));refreshCollections();department.hidden=department.options.length<=2;
 displayLogo('companySidebarLogo',v.logos?.vitovision);displayLogo('roarLogo',v.logos?.littleroar);el('filters').hidden=!rows.length;if(el('catalogViews'))el('catalogViews').hidden=!rows.length;publicSummary();initNavigation();initFilterPickers();if(el('homeView'))setFoldersVisible(true);render();populateShowroomVisuals();populateFlagship();
}).catch(()=>{el('status').textContent='The catalog is currently unavailable. Please visit again later.'});
})();