(function(root,factory){const m=factory();if(typeof module==='object'&&module.exports)module.exports=m;else root.SmartDriveModel=m})(typeof globalThis!=='undefined'?globalThis:this,function(){
"use strict";
const isNumber=x=>typeof x==='number'&&Number.isFinite(x);
const nullable=x=>x===null||isNumber(x)&&x>=0;
const nonnegativeInteger=x=>Number.isInteger(x)&&x>=0;
function validate(dataset){
 if(!dataset||dataset.schema_version!==1||!dataset.provenance||!dataset.provenance.source||typeof dataset.provenance.description!=='string'||!Array.isArray(dataset.rows))throw Error('Invalid replay schema.');
 const seen=new Set();
 for(const r of dataset.rows){
  if(!r||!Number.isInteger(r.zone_id)||r.zone_id<=0||typeof r.zone_name!=='string'||!r.zone_name.trim()||typeof r.timestamp!=='string'||!/^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:00:00(?:Z|[+-][0-9]{2}:[0-9]{2})?$/.test(r.timestamp)||!nonnegativeInteger(r.actual)||!nullable(r.xgboost)||!nullable(r.baseline))throw Error('Invalid replay row.');
  const key=r.timestamp+'|'+r.zone_id;if(seen.has(key))throw Error('Duplicate zone-hour.');seen.add(key);
 }
 return dataset;
}
function summarize(rows){
 const pairs=rows.filter(r=>isNumber(r.xgboost)&&isNumber(r.actual));const n=pairs.length;
 if(!n)return {pairs:0,mae:null,rmse:null,bias:null,actual_total:null,prediction_total:null,buckets:[0,0,0,0,0]};
 let mae=0,mse=0,bias=0,actual_total=0,prediction_total=0;const buckets=[0,0,0,0,0];
 for(const r of pairs){const e=r.xgboost-r.actual,a=Math.abs(e);mae+=a;mse+=e*e;bias+=e;actual_total+=r.actual;prediction_total+=r.xgboost;buckets[a<1?0:a<5?1:a<10?2:a<25?3:4]++}
 return {pairs:n,mae:mae/n,rmse:Math.sqrt(mse/n),bias:bias/n,actual_total,prediction_total,buckets};
}
function filteredRows(rows,query,sort='prediction'){
 const term=String(query||'').trim().toLowerCase();
 const filtered=rows.filter(r=>!term||[r.zone_name,String(r.zone_id),r.borough||''].some(x=>x.toLowerCase().includes(term)));
 const value=r=>sort==='actual'?r.actual:sort==='error'?(r.xgboost===null?-Infinity:Math.abs(r.xgboost-r.actual)):(r.xgboost??-Infinity);
 return filtered.sort((a,b)=>sort==='zone'?a.zone_name.localeCompare(b.zone_name)||a.zone_id-b.zone_id:(value(b)-value(a)||a.zone_id-b.zone_id));
}
function baseline(previous,observed=null){
 if(!nonnegativeInteger(previous)||previous>1000000||observed!==null&&(!nonnegativeInteger(observed)||observed>1000000))throw Error('Enter a whole, nonnegative count from 0 to 1,000,000.');
 return {model:'previous_hour_naive',prediction:previous,observed,error:observed===null?null:Math.abs(previous-observed)};
}
return {validate,summarize,filteredRows,baseline};
});
