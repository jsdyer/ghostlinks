import {batchAddresses,checkLabel} from './batch-model.mjs';
import {availableURL,replayURL,captureLabel,waybackCalendar} from './model.mjs';
const $=id=>document.getElementById(id);
let rows=[],generation=0;
const node=(tag,text)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;return e;};
const link=(text,href)=>Object.assign(node('a',text),{href,target:'_blank',rel:'noopener noreferrer'});
function render(){
  $('batch-rows').replaceChildren(...rows.map(r=>{const row=node('tr');
    row.append(node('td',r.url),node('td',r.current+(r.http?' · '+r.http:'')),node('td',r.archiveStatus));
    const cell=node('td');cell.append(link(r.archive?'Open capture':'Archive calendar',r.archive||waybackCalendar(r.url)));row.append(cell);return row;}));
  $('batch-export').disabled=!rows.length;
}
$('batch-form').addEventListener('submit',async event=>{
  event.preventDefault();let urls;try{urls=batchAddresses($('batch-input').value);}catch(e){$('batch-status').textContent=e.message;return;}
  const token=++generation;$('batch-run').disabled=true;$('batch-stop').hidden=false;
  rows=urls.map(url=>({url,current:'Not checked',http:null,archiveStatus:'Waiting',checkedAt:null}));render();
  for(let i=0;i<rows.length;i++){
    if(token!==generation)break;const record=rows[i];$('batch-status').textContent='Checking '+(i+1)+' of '+rows.length+'…';
    if($('check-live').checked){
      try{const response=await fetch(record.url,{method:'HEAD',credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(7000)});
        record.http=response.status;record.current=checkLabel(response.status);record.finalUrl=response.url;
      }catch{record.current='Inconclusive: browser restriction or network error';}
    }
    if(token!==generation)break;
    try{const response=await fetch(availableURL(record.url,$('batch-date').value),{credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(12000)});
      if(!response.ok)throw Error();const data=await response.json(),closest=data.archived_snapshots?.closest;
      record.archive=closest?.available?replayURL(closest.url,closest.timestamp):'';
      record.archiveStatus=record.archive?captureLabel(closest.timestamp):'No capture returned';
    }catch{record.archiveStatus='Archive lookup unavailable';}
    record.checkedAt=new Date().toISOString();if(token!==generation)break;render();
    if(i+1<rows.length)await new Promise(resolve=>setTimeout(resolve,1000));
  }
  if(token===generation){$('batch-status').textContent='Finished '+rows.filter(r=>r.checkedAt).length+' checks. An inconclusive response does not mean a link is dead.';$('batch-run').disabled=false;$('batch-stop').hidden=true;}
});
$('batch-stop').addEventListener('click',()=>{generation++;$('batch-run').disabled=false;$('batch-stop').hidden=true;$('batch-status').textContent='Stopped. Completed results can be downloaded.';});
$('batch-export').addEventListener('click',()=>{const href=URL.createObjectURL(new Blob([JSON.stringify({exportedAt:new Date().toISOString(),records:rows},null,2)],{type:'application/json'}));Object.assign(node('a'),{href,download:'ghost-links-checks.json'}).click();setTimeout(()=>URL.revokeObjectURL(href),1000);});
