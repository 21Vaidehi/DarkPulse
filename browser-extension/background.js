const API='http://127.0.0.1:5000/api/analyze-url';
const HIGH_RISK=60;
const redirected=new Set();
async function analyze(tabId,url){
 if(!url||!/^https?:/i.test(url))return;
 try{
  const r=await fetch(API,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url,source:'DarkPulse Browser Extension'})});
  if(!r.ok)throw new Error('HTTP '+r.status);
  const d=await r.json();const score=Number(d.score??d.risk_score??0);const severity=d.severity||'Low';
  await chrome.storage.local.set({last:{url,score,severity,label:d.ml_label||'Local analysis',confidence:Number(d.ml_probability||0),indicators:d.indicators||[],time:new Date().toISOString()}});
  if(score>=HIGH_RISK){
   chrome.action.setBadgeText({text:'!'});chrome.action.setBadgeBackgroundColor({color:'#ef334f'});
   chrome.notifications.create('dp-'+Date.now(),{type:'basic',title:'DarkPulse blocked a risky navigation',message:`${severity} risk · ${score}/100. Review the warning page before proceeding.`,priority:2});
   const key=tabId+'|'+url;
   if(!redirected.has(key)){redirected.add(key);const warning=chrome.runtime.getURL('warning.html')+'?severity='+encodeURIComponent(severity)+'&score='+score+'&url='+encodeURIComponent(url)+'&reasons='+encodeURIComponent((d.indicators||[]).slice(0,5).join(' | '));await chrome.tabs.update(tabId,{url:warning});}
  }else{chrome.action.setBadgeText({text:''});}
 }catch(e){await chrome.storage.local.set({lastError:'DarkPulse backend unavailable. Open the desktop app first.'});}
}
chrome.tabs.onUpdated.addListener((id,change,tab)=>{if(change.status==='complete')analyze(id,tab.url)});
chrome.tabs.onRemoved.addListener(id=>{for(const k of redirected){if(k.startsWith(id+'|'))redirected.delete(k)}});
