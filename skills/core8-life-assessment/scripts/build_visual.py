#!/usr/bin/env python3
"""Build the interactive Core 8 visual (one self-contained HTML page) from results.json.

Usage: python3 build_visual.py results.json core8-visual.html
"""
import json, sys, pathlib, html

HERE = pathlib.Path(__file__).resolve().parent
BRAND = json.loads((HERE.parent / "assets" / "brand.json").read_text())

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Core 8 Assessment - __NAME__</title>
<style>
:root{--ink:__PRIMARY__;--gold:__ACCENT__;--paper:__LIGHT__;--text:__TEXT__;--muted:__MUTED__;
--focus:__FOCUS__;--building:__BUILDING__;--strength:__STRENGTH__}
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;background:var(--paper);color:var(--text)}
header{background:var(--ink);color:#fff;padding:28px 32px 24px}
.brand{color:var(--gold);font-weight:700;letter-spacing:.14em;font-size:12px;text-transform:uppercase}
h1{margin:6px 0 4px;font-size:30px}.sub{color:#bdbab3;font-size:14px}
.overall{float:right;text-align:right}.overall b{display:block;font-size:46px;color:var(--gold);line-height:1}
.overall span{font-size:12px;color:#bdbab3}
main{display:grid;grid-template-columns:minmax(320px,1fr) minmax(320px,1fr);gap:24px;padding:24px 32px;max-width:1200px;margin:0 auto}
@media(max-width:820px){main{grid-template-columns:1fr;padding:16px}.overall{float:none;text-align:left;margin-top:12px}}
.card{background:#fff;border-radius:14px;padding:20px;box-shadow:0 1px 3px rgba(0,0,0,.06)}
.hint{font-size:13px;color:var(--muted);margin:0 0 6px}
svg text{font-family:inherit}
.axis-label{cursor:pointer;font-weight:700;font-size:12px;fill:var(--ink)}
.axis-label.active{fill:var(--gold)}
.dot{cursor:pointer;transition:r .15s}.dot:hover{r:8}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.chip{border:1px solid #e2dfd7;background:#fff;border-radius:999px;padding:7px 12px;font-size:13px;cursor:pointer;display:flex;gap:8px;align-items:center}
.chip.active{background:var(--ink);color:#fff;border-color:var(--ink)}
.chip i{width:9px;height:9px;border-radius:50%;display:inline-block}
.eyebrow{font-size:11px;font-weight:700;letter-spacing:.12em;color:var(--gold);text-transform:uppercase}
.area-head{display:flex;justify-content:space-between;align-items:baseline;gap:12px}
.area-head h2{margin:4px 0;font-size:24px;color:var(--ink)}
.score{font-size:28px;font-weight:800}.score small{font-size:13px;color:var(--muted);font-weight:400}
.band{font-size:12px;font-weight:700;letter-spacing:.08em;padding:3px 9px;border-radius:999px;color:#fff}
.bar{height:9px;background:#e7e4dc;border-radius:9px;overflow:hidden;margin:10px 0 14px}.bar div{height:100%;border-radius:9px;transition:width .4s}
.note{font-size:15px;line-height:1.5;margin:0 0 12px}
blockquote{margin:0 0 16px;background:var(--paper);border-left:3px solid var(--gold);padding:10px 14px;font-style:italic;font-size:14px;line-height:1.45}
.mit{display:flex;gap:14px;padding:14px 0;border-top:1px solid #eeebe4}
.mit .n{font-size:26px;font-weight:800;color:var(--gold);min-width:22px;line-height:1}
.mit h3{margin:0 0 4px;font-size:16px;line-height:1.35;color:var(--ink)}
.mit p{margin:0 0 4px;font-size:14px;line-height:1.45}.mit .src{font-size:12px;color:var(--muted)}
.mit label{display:flex;gap:6px;align-items:center;font-size:12px;color:var(--muted);margin-top:6px;cursor:pointer}
.mit.done h3{text-decoration:line-through;color:var(--muted)}
.first{grid-column:1/-1}
.moves{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin-top:10px}
.move{background:var(--paper);border-left:3px solid var(--gold);border-radius:10px;padding:14px;cursor:pointer}
.move b{display:block;margin-top:4px;color:var(--ink);line-height:1.35}
footer{text-align:center;color:var(--muted);font-size:12px;padding:10px 0 28px}
</style></head><body>
<header><div class="overall"><b id="ov"></b><span>Overall / 10</span></div>
<div class="brand">__BUSINESS__</div><h1>Core 8 Assessment</h1><div class="sub" id="who"></div></header>
<main>
<section class="card first"><div class="eyebrow">Start here</div><h2 style="margin:4px 0 2px;color:var(--ink)">Your first 3 moves</h2>
<p class="hint">The #1 MIT from each of your 3 lowest areas. Tap one to open that area.</p><div class="moves" id="moves"></div></section>
<section class="card"><p class="hint">Tap an area on the chart or below to see its top 3 MITs.</p>
<svg id="radar" viewBox="-80 0 620 420" width="100%" role="img" aria-label="Radar chart of Core 8 scores"></svg>
<div class="chips" id="chips"></div></section>
<section class="card" id="detail" aria-live="polite"></section>
</main>
<footer>__BUSINESS__ &middot; Core 8 Assessment</footer>
<script>
const R = __DATA__;
const BAND = {Focus:'var(--focus)',Building:'var(--building)',Strength:'var(--strength)'};
const esc = s => String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let done = {}; const KEY='core8-done-'+R.name+'-'+R.date;
try{done = JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(done))}catch(e){}};
document.getElementById('ov').textContent=R.overall;
document.getElementById('who').textContent=R.name+' \u00b7 '+R.date;
const A=R.areas, n=A.length, cx=230, cy=205, r=150, NS='http://www.w3.org/2000/svg';
const ang=i=>-Math.PI/2+2*Math.PI*i/n, pt=(i,v)=>[cx+r*v/10*Math.cos(ang(i)), cy+r*v/10*Math.sin(ang(i))];
const svg=document.getElementById('radar'); let current=null;
function el(t,a){const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);return e}
function drawRadar(){
  svg.innerHTML='';
  [2,4,6,8,10].forEach(l=>svg.appendChild(el('polygon',{points:A.map((_,i)=>pt(i,l).join(',')).join(' '),fill:'none',stroke:'#e2dfd7'})));
  A.forEach((a,i)=>{const [x,y]=pt(i,10);svg.appendChild(el('line',{x1:cx,y1:cy,x2:x,y2:y,stroke:'#e2dfd7'}));
    const [lx,ly]=pt(i,11.6), c=Math.cos(ang(i));
    const t=el('text',{x:lx,y:ly+4,'text-anchor':Math.abs(c)<.3?'middle':(c>0?'start':'end'),class:'axis-label'+(current===i?' active':''),tabindex:0});
    t.textContent=a.name; t.onclick=()=>show(i); t.onkeydown=e=>{if(e.key==='Enter')show(i)}; svg.appendChild(t);});
  svg.appendChild(el('polygon',{points:A.map((a,i)=>pt(i,a.score).join(',')).join(' '),fill:'var(--gold)','fill-opacity':.28,stroke:'var(--gold)','stroke-width':2.5}));
  A.forEach((a,i)=>{const [x,y]=pt(i,a.score);
    const d=el('circle',{cx:x,cy:y,r:current===i?8:5.5,fill:BAND[a.band],stroke:'#fff','stroke-width':2,class:'dot'});
    const tt=el('title',{}); tt.textContent=a.name+': '+a.score+'/10'; d.appendChild(tt); d.onclick=()=>show(i); svg.appendChild(d);});
}
function drawChips(){const c=document.getElementById('chips'); c.innerHTML='';
  A.forEach((a,i)=>{const b=document.createElement('button'); b.className='chip'+(current===i?' active':'');
    b.innerHTML='<i style="background:'+BAND[a.band]+'"></i>'+esc(a.name)+' <b>'+a.score+'</b>'; b.onclick=()=>show(i); c.appendChild(b);});}
function show(i){current=i; const a=A[i]; drawRadar(); drawChips();
  let h='<div class="eyebrow">Area '+(i+1)+' of '+n+'</div><div class="area-head"><h2>'+esc(a.name)+'</h2><div class="score">'+a.score+'<small> / 10</small></div></div>'+
  '<span class="band" style="background:'+BAND[a.band]+'">'+a.band.toUpperCase()+'</span>'+
  '<div class="bar"><div style="width:'+a.score*10+'%;background:'+BAND[a.band]+'"></div></div>';
  if(a.coach_note) h+='<p class="note">'+esc(a.coach_note)+'</p>';
  if(a.reflection) h+='<div class="eyebrow">'+esc(a.reflection_q)+'</div><blockquote>\u201c'+esc(a.reflection)+'\u201d</blockquote>';
  h+='<div class="eyebrow">Your top 3 MITs</div>';
  a.mits.forEach((m,k)=>{const id=a.id+'-'+k, d=!!done[id];
    h+='<div class="mit'+(d?' done':'')+'"><div class="n">'+(k+1)+'</div><div><h3>'+esc(m.action)+'</h3>'+(m.why?'<p>'+esc(m.why)+'</p>':'')+
    '<div class="src">From: \u201c'+esc(m.statement)+'\u201d \u00b7 scored '+m.item_score+'/10</div>'+
    '<label><input type="checkbox" data-id="'+id+'"'+(d?' checked':'')+'> Done</label></div></div>';});
  const det=document.getElementById('detail'); det.innerHTML=h;
  det.querySelectorAll('input[type=checkbox]').forEach(cb=>cb.onchange=()=>{done[cb.dataset.id]=cb.checked; save(); cb.closest('.mit').classList.toggle('done',cb.checked)});
  if(window.innerWidth<820) det.scrollIntoView({behavior:'smooth',block:'start'});
}
const mv=document.getElementById('moves');
R.priority_areas.forEach((id,k)=>{const i=A.findIndex(a=>a.id===id), a=A[i];
  const d=document.createElement('div'); d.className='move'; d.tabIndex=0;
  d.innerHTML='<div class="eyebrow">'+(k+1)+' \u00b7 '+esc(a.name)+' \u00b7 '+a.score+'/10</div><b>'+esc(a.mits[0].action)+'</b>';
  d.onclick=()=>show(i); d.onkeydown=e=>{if(e.key==='Enter')show(i)}; mv.appendChild(d);});
show(A.findIndex(a=>a.id===R.priority_areas[0]));
</script></body></html>"""


def main(src, dst):
    R = json.loads(pathlib.Path(src).read_text())
    bc = BRAND["band_colors"]
    out = (TEMPLATE.replace("__DATA__", json.dumps(R).replace("</", "<\\/"))
           .replace("__NAME__", html.escape(R["name"]))
           .replace("__BUSINESS__", html.escape(BRAND["business"]))
           .replace("__PRIMARY__", BRAND["primary"]).replace("__ACCENT__", BRAND["accent"])
           .replace("__LIGHT__", BRAND["light"]).replace("__TEXT__", BRAND["text"]).replace("__MUTED__", BRAND["muted"])
           .replace("__FOCUS__", bc["Focus"]).replace("__BUILDING__", bc["Building"]).replace("__STRENGTH__", bc["Strength"]))
    pathlib.Path(dst).write_text(out)
    print("Visual written:", dst)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
