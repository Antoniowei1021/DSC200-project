/* Shared browser and Node logic. Original rental prices are never overwritten. */
(function(root){
  'use strict';
  function validateResidents(residents=1) {
    if(!Number.isSafeInteger(residents)||residents<1)throw new Error('Residents must be a positive whole number.');
    return residents;
  }
  function perPersonRent(price,residents=1) {
    validateResidents(residents);
    if(typeof price!=='number'||!Number.isFinite(price)||price<=0)throw new Error('Rent must be a positive finite number.');
    return price/residents;
  }
  function filterRecords(rows,{budget=null,bedrooms=null,distance=null,residents=1,maxPerPerson=null}={}) {
    validateResidents(residents);
    for(const [name,value] of Object.entries({budget,bedrooms,distance,maxPerPerson})) {
      if(value!==null&&(typeof value!=='number'||!Number.isFinite(value)||value<0))throw new Error(name+' must be a finite nonnegative number.');
    }
    if(bedrooms!==null&&!Number.isInteger(bedrooms))throw new Error('Bedrooms must be an integer.');
    return rows.filter(r=>Number.isFinite(r.price)&&r.price>0&&Number.isFinite(r.distanceToCampusMiles)&&r.distanceToCampusMiles>=0&&r.distanceToCampusMiles<=10&&(budget===null||r.price<=budget)&&(bedrooms===null||r.bedrooms===bedrooms)&&(distance===null||r.distanceToCampusMiles<=distance)&&(maxPerPerson===null||perPersonRent(r.price,residents)<=maxPerPerson));
  }
  function groupLocations(rows) {
    const groups=new Map();
    for(const row of rows){
      if(!Number.isFinite(row.latitude)||!Number.isFinite(row.longitude)||Math.abs(row.latitude)>90||Math.abs(row.longitude)>180)continue;
      const key=String(row.latitude)+','+String(row.longitude);
      if(!groups.has(key))groups.set(key,{key,latitude:row.latitude,longitude:row.longitude,rows:[]});
      groups.get(key).rows.push(row);
    }
    return Array.from(groups.values());
  }
  function csvExport(rows,residents=1,snapshot='2026-11-16') {
    validateResidents(residents);
    const cols=['formattedAddress','city','zipCode','bedrooms','price','squareFootage','distanceToCampusMiles','propertyType'];
    const quote=v=>'"'+String(v??'').replaceAll('"','""')+'"';
    return [['snapshotDate',...cols,'assumedResidents','estimatedPerPersonMonthlyRentUSD'].join(','),...rows.map(r=>[snapshot,...cols.map(c=>r[c]),residents,perPersonRent(r.price,residents).toFixed(2)].map(quote).join(','))].join('\r\n');
  }
  const api={filterRecords,perPersonRent,validateResidents,groupLocations,csvExport};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.RentalFilters=api;
})(typeof globalThis==='undefined'?this:globalThis);
