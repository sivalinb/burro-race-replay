"""A self-contained canvas course replay; the actual coordinates stay in the local browser."""
import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def replay_html(data, real=False):
    points = [{k: p[k] for k in ["elapsed_s", "lat", "lon", "distance_m", "segment"]} for p in data["route"]]
    image = base64.b64encode((ROOT/"assets/siva-and-miles.png").read_bytes()).decode()
    payload = json.dumps({"points": points, "elapsed": data["race"]["elapsed_s"], "real": real}, allow_nan=False).replace("</", "<\\/")
    return HTML.replace("__DATA__", payload).replace("__IMAGE__", image)


HTML = '''<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;background:#132e2c;color:#f9f6e9;font:15px system-ui,sans-serif}
.wrap{padding:20px;border-radius:20px}.head{display:flex;justify-content:space-between;align-items:center;margin-bottom:8px}
.tag{font-size:12px;color:#9ce2c5;letter-spacing:1px}.map{position:relative;height:360px;border-radius:15px;overflow:hidden;background:#214640}
canvas{width:100%;height:100%}.marker{position:absolute;width:120px;height:90px;object-fit:contain;transform:translate(-50%,-72%);pointer-events:none;filter:drop-shadow(0 8px 5px #0004)}
.north{position:absolute;right:15px;top:12px;font-size:13px;color:#cadbd1}.legend{position:absolute;bottom:12px;left:18px;color:#c5d8cb;font-size:12px}
.controls{display:flex;gap:12px;align-items:center;margin:16px 0 12px}button,select{border:0;border-radius:8px;background:#f1b65e;color:#143430;padding:10px 16px;font-weight:700;cursor:pointer}
input{flex:1;accent-color:#f1b65e}.time{font-size:18px;font-variant-numeric:tabular-nums;min-width:94px}.foot{font-size:12px;color:#c2d3c7;line-height:1.6}
</style></head><body><div class="wrap"><div class="head"><b>Siva & Miles · course replay</b><span class="tag" id="source"></span></div>
<div class="map" id="map"><canvas id="canvas"></canvas><img alt="Illustrated Siva and Miles" id="marker" class="marker" src="data:image/png;base64,__IMAGE__"><span class="north">↑ N</span><span class="legend">North-up course map · gaps remain gaps</span></div>
<div class="controls"><button id="play">▶ Play</button><button id="reset">↺</button><input aria-label="Replay time" id="scrub" type="range" min="0" value="0" step="1"><span id="clock" class="time">00:00</span><select aria-label="Replay speed" id="speed"><option value="30">30×</option><option value="60" selected>60×</option><option value="120">120×</option></select></div>
<div class="foot" id="foot"></div></div><script>
const D=__DATA__;const P=D.points;const map=document.getElementById('map'),canvas=document.getElementById('canvas'),ctx=canvas.getContext('2d'),marker=document.getElementById('marker');
const scrub=document.getElementById('scrub'),clock=document.getElementById('clock'),play=document.getElementById('play');scrub.max=D.elapsed;
document.getElementById('source').textContent=D.real?'REAL WATCH DATA · LOCAL':'FICTIONAL PUBLIC PREVIEW';
document.getElementById('foot').textContent=D.real?'Timestamp-driven illustration of the recorded course. Position is held across recording gaps. The watch measures the runner; animal welfare needs direct observation. No basemap requests are made.':'Synthetic course and readings for public demonstration. Siva’s actual workout remains available in the private local replay. This animation depicts no recorded welfare incident.';
const center=P.length?P[Math.floor(P.length/2)].lat:0,cos=Math.cos(center*Math.PI/180);let xmin=Infinity,xmax=-Infinity,ymin=Infinity,ymax=-Infinity;
for(const p of P){p.x=p.lon*cos;p.y=p.lat;xmin=Math.min(xmin,p.x);xmax=Math.max(xmax,p.x);ymin=Math.min(ymin,p.y);ymax=Math.max(ymax,p.y)}
let t=0,playing=false,last=0,W=0,H=0;const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
function xy(p){const scale=Math.min((W-180)/Math.max(1e-7,xmax-xmin),(H-100)/Math.max(1e-7,ymax-ymin));return[(p.x-(xmin+xmax)/2)*scale+W/2, H/2-(p.y-(ymin+ymax)/2)*scale]}
function indexAt(v){let lo=0,hi=P.length-1;while(lo<hi){let mid=Math.ceil((lo+hi)/2);if(P[mid].elapsed_s<=v)lo=mid;else hi=mid-1}return lo}
function draw(){W=map.clientWidth;H=map.clientHeight;const dpr=devicePixelRatio||1;if(canvas.width!==W*dpr||canvas.height!==H*dpr){canvas.width=W*dpr;canvas.height=H*dpr}ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,W,H);
ctx.strokeStyle='#ffffff0a';ctx.lineWidth=1;for(let x=0;x<W;x+=40){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,H);ctx.stroke()}for(let y=0;y<H;y+=40){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(W,y);ctx.stroke()}
if(!P.length)return;const current=indexAt(t);function path(until,color,width){ctx.strokeStyle=color;ctx.lineWidth=width;ctx.lineCap='round';ctx.lineJoin='round';ctx.beginPath();for(let i=0;i<=until;i++){const q=xy(P[i]);if(i===0||P[i].segment!==P[i-1].segment)ctx.moveTo(...q);else ctx.lineTo(...q)}ctx.stroke()}
path(P.length-1,'#82ac9560',5);path(current,'#f4bd6d',6);let q=xy(P[0]);ctx.fillStyle='#d5eee1';ctx.beginPath();ctx.arc(...q,7,0,Math.PI*2);ctx.fill();ctx.font='bold 13px system-ui';ctx.fillText('START / RETURN',q[0]+12,q[1]+23);
q=xy(P[current]);marker.style.left=q[0]+'px';marker.style.top=(q[1]+(playing&&!reduced?Math.sin(t*1.7)*3:0))+'px';scrub.value=t;let s=Math.floor(t);clock.textContent=String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0')}
play.onclick=()=>{if(t>=D.elapsed)t=0;playing=!playing;play.textContent=playing?'Ⅱ Pause':'▶ Play';last=0;draw()};scrub.oninput=()=>{t=+scrub.value;draw()};document.getElementById('reset').onclick=()=>{t=0;playing=false;play.textContent='▶ Play';draw()};
function frame(now){if(playing&&!document.hidden){if(last)t=Math.min(D.elapsed,t+(now-last)/1000*+document.getElementById('speed').value);if(t>=D.elapsed){playing=false;play.textContent='▶ Play'}draw()}last=now;requestAnimationFrame(frame)}new ResizeObserver(draw).observe(map);draw();requestAnimationFrame(frame);
</script></body></html>'''
