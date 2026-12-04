export async function request(path,method='GET',data){
 const options={method,credentials:'include',headers:{}};
 if(data!==undefined){options.headers['Content-Type']='application/json';options.body=JSON.stringify(data)}
 let response;
 try{response=await fetch('/api'+path,options)}catch{throw new Error('Cannot reach the DealHack API. Check that Node.js and MongoDB are running.')}
 let payload={};try{payload=await response.json()}catch{}
 if(!response.ok)throw new Error(payload.error||`Server error (${response.status})`);
 return payload;
}
export const api={get:p=>request(p),post:(p,d)=>request(p,'POST',d),patch:(p,d)=>request(p,'PATCH',d)};
export async function uploadFile(path,file,category){const body=new FormData();body.append('file',file);if(category)body.append('category',category);const res=await fetch('/api'+path,{method:'POST',credentials:'include',body});const data=await res.json().catch(()=>({}));if(!res.ok)throw new Error(data.error||'Upload failed');return data;}
export async function downloadFile(path,name){const res=await fetch('/api'+path,{credentials:'include'});if(!res.ok){const err=await res.json().catch(()=>({}));throw new Error(err.error||'Download failed')}const blob=await res.blob();const href=URL.createObjectURL(blob);const a=document.createElement('a');a.href=href;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(href),2000)}
export function money(n){return n==null||n===''?'Not set':new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',maximumFractionDigits:0}).format(n)}
export const BRANDS=['Website Closers','SellerForce','DealPipe'];
export const INDUSTRIES=['E-commerce','Amazon','SaaS','Agency','Wholesale','Services','Manufacturing','Other'];
export const STAGES=['Create & generate interview','Edit & send interview','Review & approve CIM','Approve listing content','Admin launch','Relaunch deal'];
export function dateTime(d){return d?new Date(d).toLocaleString(): 'Not yet'}
