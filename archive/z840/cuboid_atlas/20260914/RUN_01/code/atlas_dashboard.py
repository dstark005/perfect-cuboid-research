#!/usr/bin/env python3
"""Read-only LAN dashboard for the constraint-atlas run: serves index.html and STATUS.json."""
import argparse,hashlib,http.server,json,time
from pathlib import Path

PAGE=r'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cuboid learning lab</title><style>
:root{--bg:#f6f6f3;--panel:#fff;--text:#1c2024;--muted:#5e6770;--line:#e0e3e6;--accent:#2f6f8f;--good:#2d6a45;--warn:#9a6200;--bad:#a33;--bar:#dfe7ec}
@media (prefers-color-scheme:dark){:root{--bg:#14171a;--panel:#1c2024;--text:#e6e8ea;--muted:#9aa4ad;--line:#2f353b;--accent:#7fb6d3;--good:#7cc497;--warn:#e2b25c;--bad:#f08080;--bar:#2a3238}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif}
main{max-width:1120px;margin:auto;padding:24px 16px}h1{font-size:1.6rem;margin:0}h2{font-size:1rem;margin:0 0 10px}
.muted{color:var(--muted)}.small{font-size:.83rem}.panel{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:16px;margin:14px 0}
.row{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}.tag{border:1px solid var(--line);border-radius:5px;padding:4px 9px;font-weight:650;font-size:.8rem}
.tag.run{color:var(--accent)}.tag.ok{color:var(--good)}.tag.alert{color:var(--bad);border-color:var(--bad)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}.stat{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px}
.v{font-size:1.45rem;font-weight:650;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}.l{font-size:.8rem;color:var(--muted)}
.bar{height:12px;background:var(--bar);border-radius:6px;overflow:hidden}.bar>div{height:100%;background:var(--accent)}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:.84rem}th,td{padding:6px 8px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap}th{color:var(--muted);font-weight:550}
.num{text-align:right;font-variant-numeric:tabular-nums}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:.78rem ui-monospace,Consolas,monospace;margin:0}
.alertbox{display:none;border:2px solid var(--bad);color:var(--bad);border-radius:8px;padding:14px;margin:14px 0;font-weight:650}
</style></head><body><main>
<div class="row"><div><h1>Cuboid learning lab: data, scoreboard, NN and program evolution</h1><div class="small muted" id="upd">loading…</div><div class="small" id="campaign"></div></div><span class="tag" id="state">…</span></div>
<div class="alertbox" id="alert"></div>
<section class="panel"><div class="row"><h2>Progress to x &lt; 2<sup>32</sup></h2><span class="small muted" id="eta"></span></div>
<div class="bar"><div id="pbar" style="width:0"></div></div>
<p class="small muted" id="frontier"></p></section>
<div class="grid" id="stats"></div>
<div class="grid" style="margin-top:10px" id="stats2"></div>
<section class="panel"><h2>What this run is</h2><p class="small">For every whole-number edge x, it takes every pair of partners y&lt;z (where x²+y² and x²+z² are both perfect squares) and tests them exactly for all 6-of-7 near-perfect cuboids: <b>Euler bricks</b> (y²+z² square), <b>face cuboids</b> (x²+y²+z² square), <b>edge cuboids</b> (x²+z²−y² square) and <b>imaginary edge cuboids</b>. A pair passing both brick and face tests would be a perfect cuboid and raises an alert. This is training and evaluation data for search-guidance models. Edges below 2³² are far inside published search bounds, so zero perfect cuboids is expected, and this is not new coverage. Validated exactly against brute force and against Rathbun's Integer Cuboid Table (every object to 10⁶ matched).</p></section>
<section class="panel"><h2>Scoreboard: finding objects that are new at scale 10<sup>11</sup>–2·10<sup>11</sup></h2>
<p class="small muted">Every strategy picks the order in which to run exact pair tests. The numbers show the fraction of the <b id="sbn">…</b> objects found after spending a given fraction of all ~4·10<sup>15</sup> pair tests in that band (lift = how many times better than random). Models only saw edges below 4.3·10<sup>9</sup>. The test band is ground truth from Rathbun's complete table, and is never used to choose or tune anything.</p>
<div class="tw"><table id="sb"></table></div></section>
<section class="panel"><h2>Program leaderboard — who invented what</h2>
<p class="small muted">Every search heuristic written by the evolution loop, ranked by its score (scale-weighted objects per core-minute of exact search). Programs backed by 3 or more independent runs rank above single-run scores. <b>qwen</b> = local Qwen 27B, <b>opus</b> = Claude Opus via ask-opus, <b>fable</b> = Claude Fable 5.1 via ask-fable (1 in 10 queries; Opus 1 in 4; Qwen the rest), <b>seed</b> = starting heuristic. ★ = current champion (used live in the hunt). Click a row to see its code.</p>
<div id="lbsum" class="small"></div><div class="tw" id="lb">loading…</div>
<details style="margin-top:10px"><summary>Champion lineage</summary><div class="tw" id="lineage"></div></details>
<details style="margin-top:6px"><summary>Scores under earlier judges</summary><p class="small muted">Earlier judges allowed memorizing known edges (before 01:09 UTC), added bricks and faces instead of requiring both, or counted finds that no perfect cuboid could share. These scores are not comparable; the right column shows the same program re-scored by the current judge where available.</p><div class="tw" id="older"></div></details></section>
<section class="panel"><h2>Closed-loop hunt in unexplored territory (evolve → exact search → select)</h2>
<p class="small muted">Proposal arms pick edges. hunt256 tests primitive pairs exactly with 256-bit integers. <b>NEW</b> = every real edge exceeds 2·10¹¹, i.e. beyond Rathbun's complete table. Smaller finds are audited against that table; any mismatch is an alarm. Arms: <b>evolved</b> (the deployed champion program), <b>mutate</b> (perturbs past finds), <b>smooth</b> (the best hand-written starting program, frozen: the control that shows whether evolution helps), <b>seedpattern</b>, <b>random</b>. The generator network was retired on 2026-09-15 (yield 0.07 finds per core-hour, 8× worse than random); its GPU now runs a second Qwen server and its CPU share went to evolution.</p>
<div id="huntalert" class="alertbox"></div><div id="hunt" class="small">not started</div></section>
<div class="two" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:14px">
<section class="panel" style="margin:0"><h2>Evolution (history) — the campaign now runs on OpenEvolve: <a href="http://192.0.2.1:8804/" style="color:inherit">dashboard on port 8804</a></h2><p class="small muted">Qwen writes <code>propose(rng)</code> programs that pick which edges to search. Each program is scored by running the exact search on edges 10⁷–10¹¹, with bigger finds weighted more (all audited against Rathbun). A program becomes champion only on the average of 3 independent runs, champions are re-tested periodically, and deployment needs 3 paired runs at 10⁹–10¹¹ against the deployed champion. Programs are scored on 3 CPU groups in parallel. The champion runs live as the <b>evolved</b> arm of the hunt.</p><div id="prop" class="small">not started</div><details><summary>Earlier pair-ranking evolution (retired, overfit)</summary><div id="evo" class="small"></div></details></section>
<section class="panel" style="margin:0"><h2>Neural network (retired)</h2><div id="nn" class="small">not started</div></section></div>
<div class="panel"><h2>Bands (by power of two)</h2><div class="tw"><table id="bands"></table></div></div>
<div class="panel"><h2>Latest found objects</h2><pre id="recent"></pre></div>
<div class="panel"><h2>Errors</h2><pre id="errors" class="small">none</pre></div>
</main><script>
const f=n=>n==null?'—':Number(n).toLocaleString();
const big=s=>{try{return BigInt(s).toLocaleString()}catch(e){return s}};
function stat(v,l){return `<div class="stat"><div class="v">${v}</div><div class="l">${l}</div></div>`}
async function tick(){
 const ru=await j('RUN_UNTIL.json');if(ru){const ms=Date.parse(ru.until_utc)-Date.now();document.getElementById('campaign').innerHTML=`<b>campaign runs until ${ru.until_utc.replace('T',' ').slice(0,16)} UTC</b> (${ms>0?(ms/3600000).toFixed(1)+' h left':'ended'}) · live end time: edit RUN_UNTIL.json to extend or shorten, no restart · hunts, proposer and generator auto-continue`}
 let d;try{d=await (await fetch('STATUS.json?'+Date.now())).json()}catch(e){document.getElementById('upd').textContent='status unavailable';return}
 const t=d.totals;const st=document.getElementById('state');st.textContent=d.state;
 st.className='tag '+(d.state==='RUNNING'?'run':d.state==='COMPLETE'?'ok':d.alerts.length?'alert':'');
 document.getElementById('upd').textContent='updated '+d.updated_utc.replace('T',' ').slice(0,19)+' UTC · started '+d.started_utc.slice(0,16).replace('T',' ')+' · deadline '+d.deadline_utc.slice(0,16).replace('T',' ')+' UTC · '+d.workers+' cores';
 const pct=100*d.x_complete/d.x_target;document.getElementById('pbar').style.width=pct.toFixed(3)+'%';
 document.getElementById('frontier').textContent=`${f(d.x_complete)} of ${f(d.x_target)} edges done (${pct.toFixed(2)}%). Every x below ${f(d.contiguous_frontier)} is complete. ${d.tasks_complete}/${d.tasks_total} tasks, ${d.tasks_running} running.`;
 const eta=d.est_remaining_seconds;document.getElementById('eta').textContent=eta?`model ETA ≈ ${(eta/3600).toFixed(1)} h of wall time`:'';
 document.getElementById('stats').innerHTML=stat(big(t.B),'Euler bricks (primitive)')+stat(big(t.F),'face cuboids')+stat(big(t.E),'edge cuboids')+stat(big(t.I??0),'imaginary edge cuboids')+stat(String(d.alerts.length),'perfect cuboid alerts');
 document.getElementById('stats2').innerHTML=stat(big(t.pairs),'partner pairs tested exactly')+stat(big(t.neg),'uniform negative samples')+stat(big(t.hard),'hard negative rows')+stat(d.x_per_second?f(Math.round(d.x_per_second)):'—','edges / second');
 const al=document.getElementById('alert');if(d.alerts.length){al.style.display='block';al.textContent='PERFECT CUBOID CANDIDATE — audit required: '+JSON.stringify(d.alerts)}else al.style.display='none';
 let rows='<tr><th>band</th><th class="num">x from</th><th class="num">tasks done</th><th>status</th></tr>';
 for(const [k,b] of Object.entries(d.bands)){rows+=`<tr><td>2^${k}</td><td class="num">${f(2**Number(k))}</td><td class="num">${b.done}/${b.tasks}</td><td>${b.done===b.tasks?'complete':b.done?'in progress':'queued'}</td></tr>`}
 document.getElementById('bands').innerHTML=rows;
 document.getElementById('recent').textContent=(d.recent_hits||[]).slice().reverse().map(r=>{const [ty,x,y,z]=r.split(',');return ({B:'Euler brick',F:'face cuboid',E:'edge cuboid',I:'imaginary edge',P:'PERFECT?'}[ty]||ty)+'  x='+x+'  y='+y+'  z='+z}).join('\n')||'none yet';
 document.getElementById('errors').textContent=d.errors.length?JSON.stringify(d.errors,null,1):'none';
}
const pct4=v=>(100*v).toFixed(v<0.01?3:1)+'%';
async function j(u){try{const r=await fetch(u+'?'+Date.now());return r.ok?await r.json():null}catch(e){return null}}
function sbRow(name,res){const bs=Object.keys(res);return `<tr><td>${name}</td>`+bs.map(b=>`<td class="num">${pct4(res[b].recall)} <span class="muted">(×${Number(res[b].lift).toLocaleString()})</span></td>`).join('')+'</tr>'}
async function hunt(){
 const bands=[['frontier band (2·10¹¹–10¹³)',await j('HUNT_NEAR.json')],['YoYo-catalogue band (2⁵⁰–2⁵³: bodies beyond YoYo’s near-miss catalogue)',await j('HUNT_MID.json')],['far band on the Z840 (2⁵³–10¹⁸) — retired 2026-09-15, duplicated workstation; CPUs moved to evolution',await j('HUNT_FAR.json')],['far band — workstation, 8 Zen 5 cores (2⁵³–10¹⁸)',await j('HUNT_DGAME.json')]];
 let h='';let alerts=[];
 for(const [name,d] of bands){ if(!d){h+=`<p>${name}: not started</p>`;continue}
  alerts=alerts.concat(d.perfect_alerts||[]);
  h+=`<h3 style="margin:10px 0 4px;font-size:.95rem">${name}${d.novel_only?' [novel-territory pairs only]':''} — ${d.state} · <b>${d.new_objects}</b> new objects · ${d.distinct_objects} distinct · audit failures ${(d.audit_failures||[]).length}</h3>`;
  if(d.pair_tests){const pt=d.pair_tests;const pct=pt.total?100*pt.novel_territory/pt.total:0;
   h+=`<p class="small" style="border-left:3px solid var(--accent);padding-left:8px"><b>Unexplored perfect-cuboid territory:</b> <b>${big(String(pt.novel_territory))}</b> of ${big(String(pt.total))} pair tests since this counter started (${pct.toFixed(pct<1?3:1)}%) could only have produced a perfect cuboid beyond every published bound: smallest edge &gt; 5·10¹¹ (Matson), odd edge &gt; 6.49·10¹³ (Matson and this project), body &gt; 2⁵³ (YoYo).</p>`}
  if(d.compatible_tests&&d.compatible_tests.total){const ct=d.compatible_tests;
   h+=`<p class="small" style="border-left:3px solid var(--good);padding-left:8px"><b>Tests that could actually be a perfect cuboid:</b> <b>${big(String(ct.compatible))}</b> of ${big(String(ct.total))} pair tests since this counter started. These are beyond every published bound and pass every proven condition: divisibility by 3, 9, 5, 7, 11, 19 and 16, and the prime-structure theorems for edges (R2, E, E3, C411, C412, C414). ${big(String(ct.edges_excluded))} edges were skipped outright as provably impossible.</p>`}
  if(d.new_beyond){const nb=d.new_beyond;h+=`<p class="small">new objects beyond: Rathbun table <b>${nb.beyond_rathbun}</b> · Matson smallest edge (5·10¹¹) <b>${nb.beyond_matson_smallest_edge}</b> · Matson/project odd edge (6.49·10¹³) <b>${nb.odd_edge_beyond_project}</b> · YoYo catalogue (body 2⁵⁰) <b>${nb.body_beyond_yoyo_catalog}</b> · YoYo perfect-cuboid bound (body 2⁵³) <b>${nb.body_beyond_yoyo_perfect}</b> · <b>beyond all published bounds ${nb.beyond_all}</b> · compatible with every proven perfect-cuboid condition ${nb.perfect_compatible??0}</p>`}
  h+='<div class="tw"><table><tr><th>arm</th><th class="num">edges</th><th class="num">core-h</th><th class="num">new</th><th class="num">B / F / E / I</th><th class="num">new per core-h</th><th class="num">known (audited)</th></tr>';
  for(const [a,v] of Object.entries(d.arms))h+=`<tr><td>${a}</td><td class="num">${f(v.edges)}</td><td class="num">${v.core_hours}</td><td class="num">${v.new_objects}</td><td class="num">${v.new_by_type.B} / ${v.new_by_type.F} / ${v.new_by_type.E} / ${v.new_by_type.I}</td><td class="num">${v.new_per_core_hour??'—'}</td><td class="num">${v.audited_known}</td></tr>`;
  h+='</table></div>';
  if(d.hourly&&d.hourly.length){const arms=Object.keys(d.arms);
   h+='<p class="small" style="margin:8px 0 2px"><b>Trend:</b> new objects per core-hour, hour by hour (is it getting better?)</p><div class="tw"><table><tr><th>hour ending (UTC)</th>'+arms.map(a=>`<th class="num">${a}</th>`).join('')+'<th class="num">all arms</th></tr>';
   for(const r of d.hourly.slice(-12).reverse())h+=`<tr><td>${r.utc.slice(11,16)}</td>`+arms.map(a=>{const v=r.arms[a];return `<td class="num">${v&&v.rate!=null?v.rate.toFixed(2):'—'} <span class="muted">(${v?v.new:0})</span></td>`}).join('')+`<td class="num"><b>${r.total.rate!=null?r.total.rate.toFixed(2):'—'}</b> <span class="muted">(${r.total.new})</span></td></tr>`;
   h+='</table></div>'} else h+='<p class="small muted">Trend table appears after the first hour of snapshots.</p>';
  if(d.recent_new&&d.recent_new.length)h+='<pre>'+d.recent_new.slice(-6).reverse().map(o=>`${({B:'Euler brick',F:'face cuboid',E:'edge cuboid',I:'imaginary edge'})[o.kind]} via ${o.arm}: x=${o.x} y=${o.y} z=${o.z} (smallest side ${o.smallest_side})`).join('\n')+'</pre>';
 }
 document.getElementById('hunt').innerHTML=h;
 const al=document.getElementById('huntalert');if(alerts.length){al.style.display='block';al.textContent='PERFECT CUBOID CANDIDATE — independent verification: '+JSON.stringify(alerts)}else al.style.display='none';
}
const esc=t=>String(t??'').replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
const badge=a=>`<span class="tag" style="padding:1px 6px;${a==='opus'?'color:#b35c00;border-color:#d9a36a':a==='fable'?'color:#7a3fb0;border-color:#b79ad6':a==='qwen'?'color:var(--accent)':'color:var(--muted)'}">${esc(a)}</span>`;
async function leaderboard(){const d=await j('LEADERBOARD.json');if(!d||d.error){document.getElementById('lb').textContent=d?d.error:'not available';return}
 document.getElementById('lbsum').innerHTML='<p>'+Object.entries(d.by_author).map(([a,v])=>`${badge(a)} ${v.programs} programs · ${v.confirmed} confirmed · best ${v.best!=null?v.best.toFixed(1):'—'} · ${v.in_top10} in top 10`).join(' &nbsp; ')+` &nbsp; <span class="muted">(${d.total_programs_v2} programs scored by the current judge; ${d.earlier_scale_programs_v1} evaluations under earlier judges not ranked)</span></p>`;
 let h='<table><tr><th class="num">#</th><th>author</th><th>idea (program comment)</th><th class="num">score</th><th class="num">runs</th><th class="num">B/F/E/I in test</th><th>status</th></tr>';
 for(const r of d.ranked){const c=r.counts?`${r.counts.B}/${r.counts.F}/${r.counts.E}/${r.counts.I}`:'—';
  h+=`<tr><td class="num">${r.champion?'★ ':''}${r.rank}</td><td>${badge(r.author)}</td><td style="white-space:normal">${r.code?`<details><summary>${esc(r.idea)}</summary><pre>${esc(r.code)}</pre></details>`:esc(r.idea)}</td><td class="num"><b>${r.fitness.toFixed(1)}</b>${r.scores&&r.scores.length>1?` <span class="muted">(${r.scores.map(x=>x.toFixed(0)).join(', ')})</span>`:''}</td><td class="num">${r.n_evals}</td><td class="num">${c}</td><td>${r.champion?'champion':r.in_population?'in population (island '+(r.island+1)+')':'retired'}</td></tr>`}
 document.getElementById('lb').innerHTML=h+'</table>';
 document.getElementById('older').innerHTML='<table><tr><th>author</th><th>idea</th><th class="num">earlier-judge score</th><th class="num">current-judge score</th></tr>'+(d.earlier_judge_top||[]).map(o=>`<tr><td>${badge(o.author)}</td><td style="white-space:normal">${esc(o.idea)}</td><td class="num">${o.fitness.toFixed(1)}</td><td class="num">${o.rescored_under_current_judge!=null?o.rescored_under_current_judge.toFixed(1):'not re-scored'}</td></tr>`).join('')+'</table>';
 document.getElementById('lineage').innerHTML='<table><tr><th>when (UTC)</th><th>author</th><th class="num">confirmed score</th><th class="num">programs evaluated by then</th></tr>'+(d.champion_lineage||[]).map(x=>`<tr><td>${esc((x.utc||'').slice(0,16).replace('T',' '))}</td><td>${badge(x.author||'—')}</td><td class="num">${x.fitness.toFixed(1)}</td><td class="num">${x.evaluated}</td></tr>`).join('')+'</table>'}
async function proposer(){const d=await j('PROPOSER_STATUS.json');if(!d)return;const b=d.best;
 document.getElementById('prop').innerHTML=`<p>state <b>${d.state}</b> · programs evaluated <b>${d.evaluated}</b> (rejected ${d.rejected}) · improvements ${d.history.length} · audit failures ${d.audit_failures}</p>`+
 (d.by_author?`<p>by author: `+Object.entries(d.by_author).map(([k,v])=>`<b>${k}</b> ${v.valid}/${v.evaluated} valid, best ${v.best!=null?v.best.toFixed(1):'—'}, champions ${v.became_champion}`).join(' · ')+` · Opus requests ${d.opus_requests||0}, answered ${d.opus_answered||0} · Fable 5.1 requests ${d.fable_requests||0}, answered ${d.fable_answered||0}</p>`:'')+(b?`<p>champion: <b>${b.fitness.toFixed(1)}</b> scale-weighted objects per core-minute, mean of ${b.n_evals||1} independent runs ${b.scores?JSON.stringify(b.scores.map(x=>+x.toFixed(1))):''} (${b.origin}) · counts ${JSON.stringify(b.info.counts)} · champion re-checks ${d.rechecks||0}</p><pre>${b.code.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c])).slice(0,2500)}</pre>`:'')}
async function extra(){
 const sb=await j('SCOREBOARD.json');const nn=await j('NN_STATUS.json');const ev=await j('EVOLVE_STATUS.json');
 if(sb){document.getElementById('sbn').textContent=Number(sb.distinct_test_objects).toLocaleString();
  const bs=Object.keys(sb.rows[Object.keys(sb.rows)[0]]);let h='<tr><th>strategy</th>'+bs.map(b=>`<th class="num">${Number(b)*100}% of tests</th>`).join('')+'</tr>';
  for(const [k,v] of Object.entries(sb.rows))h+=sbRow(k,v);
  if(nn&&nn.test_results)for(const [k,v] of Object.entries(nn.test_results))h+=sbRow('neural net (V100) — '+k,v);
  if(ev&&ev.latest_test_report&&ev.latest_test_report.test){const t=ev.latest_test_report.test;h+=sbRow('evolved program (champion) — all types',t.all);h+=sbRow('evolved program — Euler brick',t.B);h+=sbRow('evolved program — face cuboid',t.F)}
  document.getElementById('sb').innerHTML=h}
 if(nn){const hist=nn.history||[];const last=hist[hist.length-1];
  document.getElementById('nn').innerHTML=`<p>state <b>${nn.state}</b> · epochs ${hist.length} · best validation fitness <b>${nn.best_val_fitness!=null?Number(nn.best_val_fitness).toFixed(5):'—'}</b> (epoch ${nn.best_epoch})</p>`+
   (last?`<p class="muted">last epoch loss ${last.loss.toFixed(4)}, ${last.seconds.toFixed(0)} s</p>`:'')+`<p class="muted">Fitness = mean over 0.01%, 0.1%, 1% budgets of √(recall bricks × recall faces) on the [2³¹,2³²) validation band.</p>`}
 if(ev){const b=ev.best;const tr=ev.latest_test_report;
  document.getElementById('evo').innerHTML=`<p>state <b>${ev.state}</b> · programs evaluated <b>${Number(ev.evaluated).toLocaleString()}</b> (rejected ${ev.rejected}) · LLM tokens ${Number(ev.llm_tokens).toLocaleString()}</p>`+
   (b?`<p>champion validation fitness <b>${b.fitness.toFixed(5)}</b> (${b.origin}, improvements: ${ev.history.length})`+(tr&&tr.test_fitness!=null?` · held-out test fitness <b>${tr.test_fitness.toFixed(5)}</b>`:'')+`</p><pre>${b.code.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]))}</pre>`:'')}
}
tick();extra();hunt();setInterval(tick,5000);setInterval(extra,15000);setInterval(hunt,10000);proposer();setInterval(proposer,15000);leaderboard();setInterval(leaderboard,30000);
</script></body></html>'''


_LB={'t':0,'data':None}
CURRENT_JUDGE=5   # only evaluations stamped with the current judge version are ranked


def build_leaderboard(directory):
    """Rank every program evaluated under the current fitness (v2) by confirmed score, with author labels."""
    if time.time()-_LB['t']<30 and _LB['data'] is not None:return _LB['data']
    base=Path(directory)/'evolve_proposer'
    st=json.loads((base/'PROPOSER_STATUS.json').read_text()) if (base/'PROPOSER_STATUS.json').exists() else {}
    live={}
    for i,isl in enumerate(st.get('islands',[])):
        for p in isl:live[p['sha']]=(i,p)
    best_sha=(st.get('best') or {}).get('sha')
    progs={};v1=0;older={}
    if (base/'candidates.jsonl').exists():
        for line in open(base/'candidates.jsonl'):
            try:c=json.loads(line)
            except Exception:continue
            current=c.get('judge')==CURRENT_JUDGE
            if not current:
                v1+=1
                if c.get('fitness_version')==2 and c.get('fitness') is not None:
                    sha0=hashlib.sha256(c['code'].encode()).hexdigest()[:16];o=older.get(sha0)
                    if o is None or c['fitness']>o['fitness']:
                        older[sha0]={'author':c.get('author','qwen'),'fitness':c['fitness'],'idea':next((l.strip().lstrip('#').strip() for l in c['code'].splitlines() if l.strip().startswith('#')),'')[:120]}
                continue
            if c.get('fitness') is None:continue
            sha=hashlib.sha256(c['code'].encode()).hexdigest()[:16]
            n=len(c.get('scores') or [c['fitness']])
            prev=progs.get(sha)
            if prev is None or c.get('champion_recheck') or c.get('restart_rescore') or (n,c['fitness'])>(prev['n_evals'],prev['fitness']):
                idea=next((l.strip().lstrip('#').strip() for l in c['code'].splitlines() if l.strip().startswith('#')),'(no comment)')
                progs[sha]={'sha':sha,'author':c.get('author','qwen'),'fitness':c['fitness'],'scores':c.get('scores'),'n_evals':n,'idea':idea[:160],
                            'counts':(c.get('info') or {}).get('counts'),'utc':c['utc'],'code':c['code']}
    for sha,(i,p) in live.items():   # live population carries re-checked scores; seeds are only here
        if sha in progs:
            progs[sha].update({'fitness':p['fitness'],'n_evals':p.get('n_evals',progs[sha]['n_evals']),'island':i,'in_population':True})
        else:
            progs[sha]={'sha':sha,'author':p.get('origin','seed'),'fitness':p['fitness'],'n_evals':p.get('n_evals',1),'idea':'starting heuristic (seed)' if p.get('origin')=='seed' else '(restored program)',
                        'island':i,'in_population':True,'code':None,'counts':None,'utc':None,'scores':None}
    rows=sorted(progs.values(),key=lambda r:(-(r['n_evals']>=3),-r['fitness']))
    for k,r in enumerate(rows,1):r['rank']=k;r['champion']=(r['sha']==best_sha);r.setdefault('in_population',False)
    by_author={}
    for r in rows:
        a=by_author.setdefault(r['author'],{'programs':0,'confirmed':0,'best':None,'in_top10':0})
        a['programs']+=1;a['confirmed']+=r['n_evals']>=3;a['best']=r['fitness'] if a['best'] is None else max(a['best'],r['fitness']);a['in_top10']+=r['rank']<=10
    for sha,o in older.items():o['rescored_under_current_judge']=progs[sha]['fitness'] if sha in progs else None
    data={'updated':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'ranked':rows[:40],'total_programs_v2':len(rows),'earlier_scale_programs_v1':v1,
          'earlier_judge_top':sorted(older.values(),key=lambda o:-o['fitness'])[:12],
          'by_author':by_author,'champion_lineage':st.get('history',[])}
    _LB.update(t=time.time(),data=data);return data


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self,*a,directory=None,**k):super().__init__(*a,directory=directory,**k)
    def do_GET(self):
        p=self.path.split('?')[0]
        if p in ('/','/index.html'):
            b=PAGE.encode();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
        if p=='/LEADERBOARD.json':
            try:b=json.dumps(build_leaderboard(self.directory)).encode()
            except Exception as e:b=json.dumps({'error':str(e)}).encode()
            self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store')
            self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
        if p in ('/STATUS.json','/SCOREBOARD.json','/NN_STATUS.json','/EVOLVE_STATUS.json','/HUNT_NEAR.json','/HUNT_MID.json','/HUNT_FAR.json','/HUNT_DGAME.json','/PROPOSER_STATUS.json','/RUN_UNTIL.json'):
            f=Path(self.directory)/p.lstrip('/')
            if p=='/EVOLVE_STATUS.json':f=Path(self.directory)/'evolve'/'EVOLVE_STATUS.json'
            if p=='/HUNT_NEAR.json':f=Path(self.directory)/'hunt_near'/'HUNT_STATUS.json'
            if p=='/HUNT_FAR.json':f=Path(self.directory)/'hunt_far'/'HUNT_STATUS.json'
            if p=='/HUNT_MID.json':f=Path(self.directory)/'hunt_mid'/'HUNT_STATUS.json'
            if p=='/HUNT_DGAME.json':f=Path(self.directory)/'hunt_dgame'/'HUNT_STATUS.json'
            if p=='/PROPOSER_STATUS.json':f=Path(self.directory)/'evolve_proposer'/'PROPOSER_STATUS.json'
            if not f.exists():self.send_error(404);return
            b=f.read_bytes() if f.exists() else b'{}'
            self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store')
            self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
        self.send_error(404)
    def do_POST(self):self.send_error(405)
    def log_message(self,*a):pass


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--directory',required=True);ap.add_argument('--port',type=int,default=8803)
    a=ap.parse_args()
    srv=http.server.ThreadingHTTPServer(('0.0.0.0',a.port),lambda *x,**k:H(*x,directory=a.directory,**k))
    srv.serve_forever()


if __name__=='__main__':main()
