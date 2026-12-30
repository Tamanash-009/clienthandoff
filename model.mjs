export const schema = {
 inventory: {label:'Site inventory', fields:['item','location','owner'], statuses:['pending','confirmed','not applicable']},
 access: {label:'Access & setup',fields:['item','placeholder','owner'],statuses:['pending','confirmed','not applicable']},
 criteria:{label:'Acceptance checks',fields:['item','method','owner'],statuses:['pending','passed','failed','not applicable']},
 issues:{label:'Open issues',fields:['item','next action','owner'],statuses:['open','resolved']},
 support:{label:'Support boundaries',fields:['item','boundary','owner'],statuses:['pending','confirmed','not applicable']}
};
const safe = v => typeof v==='string' ? v.trim().slice(0,500) : '';
export const redact = s => safe(s).replace(/(?:https?:\/\/)[^\s/@]+:[^\s/@]+@[^\s]+/gi,'[redacted credential URL]').replace(/\b(?:sk-[A-Za-z0-9_-]{8,}|gh[pousr]_[A-Za-z0-9]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----.*)/g,'[redacted]').replace(/\b(password|token|api[_ -]?key|secret)\s*[:=]\s*[^\s,;]+/gi,'$1=[redacted]').replace(/[\r\n]+/g,' ');
const emptyRows=()=>Object.fromEntries(Object.keys(schema).map(k=>[k,[]]));
export const blank=()=>({version:1,title:'Untitled handoff',release:'',owner:'',rows:emptyRows()});
export function normalise(raw){
 if(!raw||raw.version!==1||typeof raw.rows!=='object'||raw.rows===null) throw new Error('Invalid version or missing rows');
 const out=blank();
 for(const k of ['title','release','owner']) out[k]=redact(raw[k]);
 if(!out.title)out.title='Untitled handoff';
 for(const [k,spec] of Object.entries(schema)){
  if(!Array.isArray(raw.rows[k])||raw.rows[k].length>100) throw Error('Invalid '+k);
  out.rows[k]=raw.rows[k].map((r,i)=>{
    if(!r||!Array.isArray(r.values)||r.values.length!==3||!spec.statuses.includes(r.status))throw Error('Invalid row in '+k);
    const values=r.values.map(redact);
    if(k==='access'&&values[1]&&!/^[A-Z][A-Z0-9_]{1,63}$/.test(values[1]))values[1]='PLACEHOLDER_ONLY';
    if(!values[0])throw Error('Missing item in '+k);
    return {id:k+'-'+i,values,status:r.status};
  })
 }
 return out;
}
export function append(state,key,values,status){const copy=structuredClone(state);if(!schema[key])throw Error('Unknown checklist');copy.rows[key].push({values,status});return normalise(copy);}
export function tally(state){
 const rows=Object.entries(normalise(state).rows).flatMap(([k,list])=>list.map(r=>({key:k,status:r.status})));
 const closed=rows.filter(r=>['confirmed','passed','resolved','not applicable'].includes(r.status)).length;
 return {total:rows.length,closed,open:rows.length-closed,failed:rows.filter(r=>r.status==='failed').length};
}
const md=s=>redact(s).replace(/[\\|\[\]<>#*_`]/g,'\\$&');
export function exportPackage(state){
 const s=normalise(state), count=tally(s);
 return {version:1,project:s.title,release:s.release,summary:count,sections:Object.entries(schema).map(([k,spec])=>({section:spec.label,fields:spec.fields,items:s.rows[k].map(r=>({item:r.values[0],detail:k==='access' ? (r.values[1]||'PLACEHOLDER_ONLY') :r.values[1],owner:r.values[2],status:r.status}))})),notice:'Manual statuses; not independently verified. No credentials or access tokens are requested.'};
}
export function markdown(state){
 const p=exportPackage(state);
 let t='# '+md(p.project)+' — handoff\n\nRelease: '+md(p.release||'Not specified')+'\n\n'+p.summary.closed+'/'+p.summary.total+' marked complete · '+p.summary.open+' unresolved\n\n'+p.notice+'\n\n';
 for(const sec of p.sections){t+='## '+sec.section+'\n\n| Item | Detail | Owner role | Status |\n|---|---|---|---|\n';for(const i of sec.items)t+='| '+[i.item,i.detail,i.owner,i.status].map(md).join(' | ')+' |\n';if(!sec.items.length)t+='| None recorded | | | |\n';t+='\n';}
 return t+'Review with the receiving owner. Use an approved separate access-transfer channel; this document does not transfer access or establish acceptance.\n';
}
export function sample(){return normalise({version:1,title:'Northline Studio · fictional',release:'1.0.0',owner:'Studio owner',rows:{
 inventory:[{values:['Marketing site','https://northline.example','Client web lead'],status:'confirmed'},{values:['Source repository','Repository reference (not credentials)','Developer'],status:'confirmed'}],
 access:[{values:['Production configuration','PUBLIC_SITE_URL','Client technical owner'],status:'confirmed'},{values:['CMS access transfer','CMS_ACCESS_ROLE','Client technical owner'],status:'pending'}],
 criteria:[{values:['Mobile navigation','Check phone menu and all page links','Client reviewer'],status:'passed'},{values:['Contact form delivery','Submit a synthetic message','Client reviewer'],status:'pending'}],
 issues:[{values:['Footer copy','Client to approve final wording','Client editor'],status:'open'}],
 support:[{values:['Warranty and maintenance','14-day defect review, new scope separate','Developer'],status:'confirmed'}]
}})}
