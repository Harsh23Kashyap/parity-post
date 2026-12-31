const $=id=>document.getElementById(id);
let data=null,length=64,family='text',failure=false,step=0,rate=1000,timer=null;
const selected=()=>failure?data.failure:data.cases.find(r=>r.n===length&&r.family===family&&r.seed===Number($('seed').value));
function stop(){clearInterval(timer);timer=null;if($('play'))$('play').textContent='Play transcript';}
function choose(){stop();step=0;render();}
function diagram(row){
  const counts=[row.adaptive.initial_candidates,...row.adaptive.steps.map(s=>s.remaining)];
  const labels=['start',...row.adaptive.steps.map(s=>s.field)];
  const max=Math.log10(counts[0]);const points=counts.map((v,i)=>[40+i*450/(counts.length-1),155-115*Math.log10(v)/max]);
  let svg='<line x1="40" y1="155" x2="500" y2="155" stroke="#8794a5"/>';
  svg+=`<polyline points="${points.map(p=>p.join(',')).join(' ')}" fill="none" stroke="#243e66" stroke-width="2"/>`;
  points.forEach((p,i)=>{svg+=`<circle cx="${p[0]}" cy="${p[1]}" r="${i===step?7:4}" fill="${i===step?'#a63a24':'#243e66'}"/><text text-anchor="middle" x="${p[0]}" y="${p[1]-14}">${counts[i]}</text><text text-anchor="middle" x="${p[0]}" y="182">${labels[i]}</text>`;});
  $('funnel-drawing').innerHTML=svg;
}
function model(row){
  const rtt=Number($('rtt').value)/1000;
  const full=row.baseline.total_bits/rate+rtt;
  const adaptive=row.adaptive.total_bits/rate+row.adaptive.rounds*rtt;
  const delta=full-adaptive;
  $('rtt-label').textContent=`${Number($('rtt').value)} ms`;
  $('latency-verdict').textContent=`Incremental is estimated ${(Math.abs(delta)*1000).toFixed(3)} ms ${delta>=0?'faster':'slower'}.`;
  $('latency-values').textContent=`Incremental: ${(adaptive*1000).toFixed(3)} ms. Full vector: ${(full*1000).toFixed(3)} ms.`;
  const threshold=row.net_bits_saved/(rate*(row.adaptive.rounds-1));
  $('break-even').textContent=threshold>0?`Break-even RTT: ${(threshold*1000).toFixed(4)} ms at this rate, excluding CPU and packet overhead.`:'No nonnegative break-even RTT: this fixture uses more bits and more exchanges.';
  const max=Math.max(row.adaptive.total_bits/rate+row.adaptive.rounds*.2,row.baseline.total_bits/rate+.2)*1.08;
  const px=t=>55+430*t/.2,py=t=>245-205*t/max;
  const line=(bits,rounds,color)=>`<path d="M ${px(0)} ${py(bits/rate)} L ${px(.2)} ${py(bits/rate+rounds*.2)}" stroke="${color}" stroke-width="3" fill="none"/>`;
  let svg='<line x1="55" y1="245" x2="485" y2="245" stroke="#8794a5"/><line x1="55" y1="35" x2="55" y2="245" stroke="#8794a5"/>';
  svg+=line(row.baseline.total_bits,1,'#243e66')+line(row.adaptive.total_bits,row.adaptive.rounds,'#a63a24');
  svg+=`<line x1="${px(rtt)}" y1="35" x2="${px(rtt)}" y2="245" stroke="#8794a5" stroke-dasharray="4 4"/><circle cx="${px(rtt)}" cy="${py(adaptive)}" r="5" fill="#a63a24"/><circle cx="${px(rtt)}" cy="${py(full)}" r="5" fill="#243e66"/>`;
  svg+='<text x="55" y="270">0</text><text x="245" y="270">100</text><text x="440" y="270">200 ms RTT</text>';
  svg+=`<text x="15" y="23">${(max*1000).toFixed(0)} ms</text><text x="28" y="249">0</text>`;
  $('latency-drawing').innerHTML=svg;
  document.querySelectorAll('[data-rate]').forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.rate)===rate)));
}
function render(){
  if(!data)return;const row=selected();const steps=row.adaptive.steps;step=Math.min(step,steps.length);const current=step?steps[step-1]:null;
  $('fixture-status').textContent=failure?'Separate posthoc failure · 9 bits · not counted in the 96 primary cases.':`Saved case ${row.id} · fixed primary study · ${row.n}-bit original / ${row.n-2}-bit received`;
  $('received').textContent=row.received;
  $('candidate-count').textContent=String(current?current.remaining:row.adaptive.initial_candidates);
  $('candidate-caption').textContent=current?.remaining===1?'original remains; exact recovery':'possible original strings';
  $('step-status').textContent=`Step ${step} of ${steps.length}. ${step===steps.length?'Decoded exactly.':step===0?'No parity received yet.':'Ambiguity remains; ask for the next field.'}`;
  $('step-buttons').innerHTML=steps.map((s,i)=>`<button data-step="${i+1}" aria-pressed="${step===i+1}">${s.field}<small>${s.payload_bits} bits + 1 feedback</small></button>`).join('');
  if(current){const packet=current.value.toString(2).padStart(current.payload_bits,'0');$('message').innerHTML=`<div class="receipt"><strong>${current.field} = ${current.value}</strong><p class="bits">${packet}</p><span class="feedback">Bob → Alice: ${current.remaining===1?'0 · ACK, stop':'1 · continue'}</span></div>`;}
  else $('message').textContent='Advance one field to inspect the actual parity payload and the decoder’s response.';
  $('examples').textContent=current?current.examples.join(' · '):'Candidate examples appear after the first field.';
  $('original').innerHTML=[...row.source].map((bit,i)=>row.deleted_indices.includes(i)?`<del>${bit}</del>`:bit).join('');
  $('recovery').textContent=`Decoded: ${row.adaptive.decoded}. Exact equality with the original: ${row.recovered_exactly?'yes':'no'}.`;
  $('adaptive-bits').textContent=`${row.adaptive.total_bits} bits`;$('adaptive-rounds').textContent=`${row.adaptive.rounds} exchanges`;$('full-bits').textContent=`${row.baseline.total_bits} bits`;
  $('savings').textContent=row.net_bits_saved>=0?`${row.net_bits_saved} bits saved, including all continue/ACK bits.`:`${-row.net_bits_saved} extra bits. The final parity field is necessary for this fixture.`;
  $('previous').disabled=step===0;$('next').disabled=step===steps.length;
  document.querySelectorAll('[data-length]').forEach(b=>b.setAttribute('aria-pressed',String(!failure&&Number(b.dataset.length)===length)));
  document.querySelectorAll('[data-family]').forEach(b=>b.setAttribute('aria-pressed',String(!failure&&b.dataset.family===family)));
  $('failure').setAttribute('aria-pressed',String(failure));$('seed').disabled=failure;
  diagram(row);model(row);
}
function resumeAfterRetry(retry) {
  if (document.activeElement !== retry) return;
  const title = document.querySelector('h1');
  title.tabIndex = -1;
  title.focus();
}
async function load(retrying = false) {
  const retry = $('retry');
  if (retry.getAttribute('aria-disabled') === 'true') return;
  if (retrying) retry.setAttribute('aria-disabled', 'true');

  $('app').hidden=true;if(!retrying) retry.hidden=true;$('load-status').textContent='Loading saved transcripts…';
  try{const response=await fetch('study.json',{cache:'no-store'});if(!response.ok)throw Error(`HTTP ${response.status}`);const parsed=await response.json();if(parsed.cases?.length!==96||!parsed.failure)throw Error('Incomplete saved evidence');data=parsed;
    $('family-table').innerHTML=Object.entries(data.summary.by_family).map(([name,v])=>`<tr><th>${name}</th><td>${v.cases}</td><td>${v.full_bits}</td><td>${v.adaptive_bits}</td><td>${v.mean_adaptive_rounds.toFixed(4)}</td></tr>`).join('');
    $('app').hidden=false;$('load-status').textContent='96 primary transcripts and one separate posthoc failure loaded.';try{$('note').value=localStorage.getItem('parity-post-note')||'';}catch{}render();
  resumeAfterRetry(retry);retry.hidden=true;}catch(error){$('load-status').textContent=`Could not load the saved transcripts (${error.message}). Try again.`;$('retry').hidden=false;} finally {
    retry.removeAttribute('aria-disabled');
  }
}
document.addEventListener('click',event=>{
  const button=event.target.closest('button');if(!button)return;
  if(button.dataset.length){length=Number(button.dataset.length);failure=false;choose();}
  if(button.dataset.family){family=button.dataset.family;failure=false;choose();}
  if(button.dataset.rate){rate=Number(button.dataset.rate);model(selected());}
  if(button.dataset.step){stop();step=Number(button.dataset.step);render();}
  if(button.id==='failure'){failure=true;choose();}
  if(button.id==='next'||button.id==='previous'){stop();step+=button.id==='next'?1:-1;render();}
  if(button.id==='reset'){stop();step=0;render();}
  if(button.id==='retry')load(true);
  if(button.id==='play'){
    if(timer){stop();return;}if(step===selected().adaptive.steps.length)step=0;
    if(matchMedia('(prefers-reduced-motion: reduce)').matches){step++;render();return;}
    button.textContent='Pause transcript';timer=setInterval(()=>{step++;render();if(step===selected().adaptive.steps.length)stop();},1000);
  }
  if(button.id==='save'||button.id==='clear')try{if(button.id==='clear'){$('note').value='';localStorage.removeItem('parity-post-note');}else localStorage.setItem('parity-post-note',$('note').value);$('note-status').textContent=button.id==='clear'?'Note cleared.':'Saved in this browser.';}catch{$('note-status').textContent='Storage unavailable. Export your review instead.';}
  if(button.id==='export'){
    const row=selected();const blob=new Blob([JSON.stringify({case:row.id,scope:failure?'Posthoc failure,not primary96':'Frozen primary fixture',step,note:$('note').value,adaptive:row.adaptive,baseline:row.baseline,latency_assumptions:{bits_per_second:rate,rtt_ms:Number($('rtt').value),network_measurement:false,excludes:'CPU,packet headers,framing,serialization'}},null,2)],{type:'application/json'});
    const url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download='parity-post-review.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);$('note-status').textContent='Review export requested.';
  }
});
document.addEventListener('change',e=>{if(e.target.id==='seed')choose();});
document.addEventListener('input',e=>{if(e.target.id==='rtt')model(selected());});
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
document.addEventListener('study:restore',()=>{stop();render();});
load();
