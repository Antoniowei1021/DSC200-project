/* Pure filtering semantics shared by the browser and parity verification. */
(function(root){
  'use strict';
  function filterRecords(rows,{budget=null,bedrooms=null,distance=null}={}) {
    for(const [name,value] of Object.entries({budget,bedrooms,distance})) {
      if(value!==null&&(typeof value!=='number'||!Number.isFinite(value)||value<0))throw new Error(name+' must be a finite nonnegative number');
    }
    if(bedrooms!==null&&!Number.isInteger(bedrooms))throw new Error('bedrooms must be an integer');
    return rows.filter(r=>Number.isFinite(r.price)&&r.price>0&&Number.isFinite(r.distanceToCampusMiles)&&r.distanceToCampusMiles>=0&&r.distanceToCampusMiles<=10&&(budget===null||r.price<=budget)&&(bedrooms===null||r.bedrooms===bedrooms)&&(distance===null||r.distanceToCampusMiles<=distance));
  }
  if(typeof module!=='undefined'&&module.exports)module.exports={filterRecords};
  else root.RentalFilters={filterRecords};
})(typeof globalThis==='undefined'?this:globalThis);
