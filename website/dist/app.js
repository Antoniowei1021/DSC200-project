'use strict';
const $ = id => document.getElementById(id);
const money = n => n.toLocaleString('en-US',{style:'currency',currency:'USD',maximumFractionDigits: n % 1 ? 2 : 0});
const median = values => { const s=[...values].sort((a,b)=>a-b),m=Math.floor(s.length/2); return s.length ? (s.length%2?s[m]:(s[m-1]+s[m])/2):null; };
const filterRecords = RentalFilters.filterRecords;
let dataset, matches=[], page=0, activeResidents=1;
let rentalMap, mapLayer, locationGroups=[], mapMarkers=new Map();
const pageSize=8;
function svgEl(name,attrs,text){const el=document.createElementNS('http://www.w3.org/2000/svg',name);Object.entries(attrs).forEach(([k,v])=>el.setAttribute(k,v));if(text!==undefined)el.textContent=text;return el;}
function drawAtlas(rows){ const layer=$('locations'); const frag=document.createDocumentFragment();rows.forEach(r=>{const x=300+(r.longitude+117.2340)*69.17*Math.cos(32.8801*Math.PI/180)*27;const y=300-(r.latitude-32.8801)*69.0*27;const c=svgEl('circle',{cx:x,cy:y,r:1.8,fill:r.price<=3000?'#745884':'#9b9488',opacity:.4});frag.append(c);});layer.replaceChildren(frag); }
function drawBedroom(){ const out=$('bedroom-chart'); dataset.bedrooms.forEach(b=>{const row=document.createElement('div');row.className='bar-row';const label=document.createElement('span');label.textContent=b.bedroom_count===0?'Studio':`${b.bedroom_count} BR`;const track=document.createElement('div');track.className='bar-track';const fill=document.createElement('div');fill.className='bar-fill';fill.style.width=`${b.median/24000*100}%`;track.append(fill);const value=document.createElement('span');value.className='bar-value';value.textContent=money(b.median);const n=document.createElement('small');n.textContent=`n = ${b.n_valid.toLocaleString()}`;value.append(n);row.append(label,track,value);out.append(row);}); }
function drawDistance(bed){const rows=dataset.distance[bed];const max=6000;const chart=svgEl('svg',{viewBox:'0 0 500 350',role:'img','aria-label':`${bed}-bedroom monthly rent: median and interquartile range by distance band`});const x=i=>76+i*90,y=v=>280-v/max*230;[0,2000,4000,6000].forEach(v=>{chart.append(svgEl('line',{x1:55,x2:470,y1:y(v),y2:y(v),stroke:'#d4d2c7'}));chart.append(svgEl('text',{x:44,y:y(v)+4,'text-anchor':'end',fill:'#666960','font-size':12},v===0?'$0':`$${v/1000}k`));});chart.append(svgEl('path',{d:rows.map((r,i)=>`${i?'L':'M'}${x(i)},${y(r.median)}`).join(' '),fill:'none',stroke:'#745884','stroke-width':1.5}));rows.forEach((r,i)=>{const px=x(i);chart.append(svgEl('line',{x1:px,x2:px,y1:y(r.q1),y2:y(r.q3),stroke:'#b6a5c0','stroke-width':9}));chart.append(svgEl('circle',{cx:px,cy:y(r.median),r:5,fill:'#745884'}));chart.append(svgEl('text',{x:px,y:y(r.q3)-14,'text-anchor':'middle',fill:'#252923','font-size':12},money(r.median)));chart.append(svgEl('text',{x:px,y:310,'text-anchor':'middle',fill:'#252923','font-size':13},r.distance_band));chart.append(svgEl('text',{x:px,y:333,'text-anchor':'middle',fill:'#666960','font-size':12},`n=${r.n_valid}`));});$('distance-chart').replaceChildren(chart); }
function displayPrice(row) { return $('map-price-mode').value==='person' ? RentalFilters.perPersonRent(row.price,activeResidents) : row.price; }
function rangeLabel(rows){const prices=rows.map(displayPrice);const low=Math.min(...prices),high=Math.max(...prices);return low===high?money(low):`${money(low)}–${money(high)}`;}
function popupContent(group){
  const box=document.createElement('div');box.className='rental-popup';
  const heading=document.createElement('h4');heading.textContent=`${group.rows.length} matching listing${group.rows.length===1?'':'s'} at this location`;box.append(heading);
  const note=document.createElement('p');note.className='popup-note';note.textContent=`Equal split across ${activeResidents} resident${activeResidents===1?'':'s'}; occupancy unverified.`;box.append(note);
  const list=document.createElement('div');list.className='popup-list';
  for(const row of group.rows){const item=document.createElement('article');const address=document.createElement('strong');address.textContent=row.formattedAddress;const price=document.createElement('p');price.textContent=`${money(row.price)} / month · ${money(RentalFilters.perPersonRent(row.price,activeResidents))} / person`;const details=document.createElement('p');details.textContent=`${row.bedrooms===0?'Studio':row.bedrooms+' BR'} · ${row.squareFootage===null?'Area not reported':row.squareFootage.toLocaleString()+' sqft'} · ${row.distanceToCampusMiles.toFixed(2)} mi from UCSD`;item.append(address,price,details);list.append(item);}box.append(list);return box;
}
function initMap(){
  if(!window.L){$('map-status').textContent='Map component unavailable. Addresses and prices remain available in the table.';$('fit-map').disabled=true;return;}
  rentalMap=L.map('rental-map',{scrollWheelZoom:false,minZoom:9,maxZoom:18,preferCanvas:true}).setView([32.8801,-117.2340],11);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'}).on('tileerror',()=>{$('tile-status').textContent='Some background tiles could not load. Listing locations and the table remain available; try again when online.';}).addTo(rentalMap);
  L.circleMarker([32.8801,-117.2340],{radius:7,color:'#fff',weight:2,fillColor:'#a34e39',fillOpacity:1}).bindTooltip('UCSD reference point',{permanent:true,direction:'top',className:'campus-label'}).addTo(rentalMap);
  L.circle([32.8801,-117.2340],{radius:16093.44,color:'#a34e39',weight:1,dashArray:'5 7',fill:false,interactive:false}).addTo(rentalMap);
  L.control.scale({imperial:true,metric:false}).addTo(rentalMap);
  mapLayer=L.layerGroup().addTo(rentalMap);
  rentalMap.on('zoomend moveend',updatePriceLabels);
}
function updatePriceLabels(){
  if(!rentalMap)return;
  const visible=locationGroups.filter(g=>rentalMap.getBounds().contains([g.latitude,g.longitude]));
  const permanent=rentalMap.getZoom()>=14&&visible.length<=80;
  const visibleKeys=new Set(visible.map(g=>g.key));
  for(const group of locationGroups){const marker=mapMarkers.get(group.key);marker.unbindTooltip();const text=document.createElement('span');text.textContent=rangeLabel(group.rows)+(group.rows.length>1?` · ${group.rows.length} listings`:'');marker.bindTooltip(text,{permanent:permanent&&visibleKeys.has(group.key),direction:'top',className:'price-label',opacity:1});}
}
function fitMap(){if(!rentalMap)return;if(locationGroups.length)rentalMap.fitBounds(locationGroups.map(g=>[g.latitude,g.longitude]),{padding:[35,35],maxZoom:15});else rentalMap.setView([32.8801,-117.2340],11);}
function renderMap(){
  if(!rentalMap)return;
  rentalMap.closePopup();mapLayer.clearLayers();mapMarkers.clear();locationGroups=RentalFilters.groupLocations(matches);
  for(const group of locationGroups){const marker=L.circleMarker([group.latitude,group.longitude],{radius:Math.min(10,4+Math.log2(group.rows.length+1)),color:'#fff',weight:1,fillColor:'#745884',fillOpacity:.85}).bindPopup(()=>popupContent(group),{maxWidth:400,minWidth:260}).addTo(mapLayer);mapMarkers.set(group.key,marker);}
  $('map-status').textContent=matches.length?`${matches.length.toLocaleString()} listings at ${locationGroups.length.toLocaleString()} locations · Prices ${$('map-price-mode').value==='person'?'per person ('+activeResidents+' residents)':'per listing'} · Zoom in for price labels`:'No matching listings on the map.';
  updatePriceLabels();
}
function showOnMap(row){if(!rentalMap)return;const key=String(row.latitude)+','+String(row.longitude);$('rental-map').scrollIntoView({behavior:'smooth',block:'center'});rentalMap.setView([row.latitude,row.longitude],17);mapMarkers.get(key)?.openPopup();}
function renderResults(){
  const n=matches.length,med=median(matches.map(r=>r.price));$('result-status').replaceChildren();
  const bold=document.createElement('strong');bold.textContent=`${n.toLocaleString()} matching listings`;
  $('result-status').append(bold,document.createTextNode(med===null?'':` · Median ${money(med)} / month · ${money(med/activeResidents)} / person (${activeResidents} resident${activeResidents===1?'':'s'})`));
  const body=$('listing-rows');body.replaceChildren();
  if(!n){const tr=document.createElement('tr'),td=document.createElement('td');td.colSpan=8;td.className='empty';td.textContent='No listings match these filters. Try a higher budget or a wider radius.';tr.append(td);body.append(tr);}
  for(const row of matches.slice(page*pageSize,(page+1)*pageSize)){
    const tr=document.createElement('tr'),address=document.createElement('td'),name=document.createElement('span'),area=document.createElement('small');name.textContent=row.formattedAddress;area.textContent=`${row.city} · ${row.zipCode}`;address.className='address-cell';address.append(name,area);tr.append(address);
    for(const value of [row.bedrooms===0?'Studio':row.bedrooms,money(row.price),money(RentalFilters.perPersonRent(row.price,activeResidents)),row.squareFootage===null?'Not reported':`${row.squareFootage.toLocaleString()} sqft`,`${row.distanceToCampusMiles.toFixed(2)} mi`,row.propertyType]){const td=document.createElement('td');td.textContent=value;tr.append(td);}
    const cell=document.createElement('td'),button=document.createElement('button');button.type='button';button.className='map-link';button.textContent='Show on map';button.setAttribute('aria-label',`Show ${row.formattedAddress} on map`);button.disabled=!rentalMap;button.addEventListener('click',()=>showOnMap(row));cell.append(button);tr.append(cell);body.append(tr);
  }
  $('page-label').textContent=n?`${page*pageSize+1}–${Math.min((page+1)*pageSize,n)} of ${n.toLocaleString()} · Price: low to high`:'0 results';$('previous').disabled=page===0;$('next').disabled=(page+1)*pageSize>=n;$('download').disabled=!n;
}
function apply(){
  if(!dataset)return;
  const number=id=>$(id).value.trim()===''?null:Number($(id).value);
  try{const residents=number('residents');const selected=filterRecords(dataset.records,{budget:number('budget'),distance:number('distance'),bedrooms:number('bedrooms'),residents,maxPerPerson:number('person-budget')});matches=selected.sort((a,b)=>a.price-b.price||a.distanceToCampusMiles-b.distanceToCampusMiles);activeResidents=residents;$('form-error').textContent='';page=0;renderResults();renderMap();fitMap();}catch(error){$('form-error').textContent=error.message;}
}
$('filters').addEventListener('submit',event=>{event.preventDefault();apply();});$('reset').addEventListener('click',()=>{$('filters').reset();apply();});
$('previous').addEventListener('click',()=>{if(page>0){page--;renderResults();}});$('next').addEventListener('click',()=>{if((page+1)*pageSize<matches.length){page++;renderResults();}});
$('fit-map').addEventListener('click',fitMap);$('map-price-mode').addEventListener('change',renderMap);
document.querySelectorAll('[data-bed]').forEach(button=>button.addEventListener('click',()=>{if(!dataset)return;document.querySelectorAll('[data-bed]').forEach(b=>{b.classList.toggle('selected',b===button);b.setAttribute('aria-pressed',String(b===button));});drawDistance(button.dataset.bed);}));
$('download').addEventListener('click',()=>{const csv=RentalFilters.csvExport(matches,activeResidents,dataset.snapshot);const url=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='ucsd-rentals-2026-11-16-filtered.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
fetch('data.json').then(response=>{if(!response.ok)throw Error('Data request failed');return response.json();}).then(data=>{dataset=data;drawAtlas(data.records);drawBedroom();drawDistance('1');initMap();apply();}).catch(()=>{$('result-status').textContent='The snapshot could not be loaded. Reload the page or use the linked project repository.';$('form-error').textContent='Interactive data is unavailable.';$('filters').querySelectorAll('input,select,button').forEach(el=>el.disabled=true);});
