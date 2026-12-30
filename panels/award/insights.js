// Award edition only. All values derive from the same A–D query frames as the replay.
function createAwardInsights(el, clock, listen, seekTo) {
  if (!el('award-distance')) return null;
  const number = v => typeof v === 'number' && Number.isFinite(v);
  const set = (id, value) => { el(id).textContent = String(value); };
  let points = [], hr = [], splits = [], gaps = [], pauses = [], slow = null, duration = 0, available = false, companion = [], simulated = false;
  let events={}, coverage=[], current=0, lastSnapshot='';
  const channel=htmlGraphics.customProperties?.replayChannel;
  const sync=typeof channel==='string'&&channel.startsWith('burro-grot:')&&typeof window.dispatchEvent==='function'&&typeof CustomEvent==='function';
  const fields=['award-distance','award-pace','award-elevation','award-hr','award-gps-sample','award-hr-sample','award-burro-pace','award-burro-hr','award-burro-water','award-companion-note','award-split','award-coverage','award-coverage-note','award-slow-note','award-pause-note','award-gap-note','award-event-clock','award-event-half','award-event-end'];
  const keys=['slow','pause','gap'];
  function paintTimeline(t) {
    set('award-event-clock',clock(t));set('award-event-half',available?clock(duration/2):'—');set('award-event-end',available?clock(duration):'—');
    el('award-event-grid').style.setProperty('--event-cursor',available&&duration>0?Math.max(0,Math.min(100,t/duration*100))+'%':'0%');
    for(const key of keys){const band=el('award-band-'+key),r=events[key];band.hidden=!available||!r||duration<=0;
      if(!band.hidden){band.style.left=Math.max(0,r[0]/duration*100)+'%';band.style.width=Math.max(0,(r[1]-r[0])/duration*100)+'%';band.setAttribute('title',clock(r[0])+'–'+clock(r[1]));}}
  }
  function publish(force=false) {
    if(!sync)return;
    const payload={available,duration,current,events:available?events:{},coverage:available?coverage:[],fields:Object.fromEntries(fields.map(id=>[id,el(id).textContent])),
      buttons:Object.fromEntries(keys.map(key=>[key,{disabled:el('award-'+key).disabled}]))};
    const serialized=JSON.stringify(payload);if(!force&&serialized===lastSnapshot)return;lastSnapshot=serialized;
    window.dispatchEvent(new CustomEvent(channel+':snapshot',{detail:payload}));
  }
  if(sync){listen(window,channel+':request',()=>publish(true));listen(window,channel+':seek',event=>{const key=event.detail?.key;if(!available||!keys.includes(key))return;const btn=el('award-'+key),t=Number(btn.dataset.time);if(!btn.disabled&&btn.dataset.time!==''&&number(t))seekTo(t);});}

  function prior(rows, time) {
    let l=0, h=rows.length;
    while(l<h){const m=(l+h)>>1;if(rows[m].elapsed_s<=time)l=m+1;else h=m;}
    return rows[l-1] || null;
  }
  function distanceTime(meters) {
    if (!points.length) return null;
    if(meters===0) return points[0].elapsed_s;
    for(let i=1;i<points.length;i++){
      const a=points[i-1],b=points[i];
      if(a.segment===b.segment && b.distance_m>a.distance_m && a.distance_m<=meters && meters<=b.distance_m)
        return a.elapsed_s+(b.elapsed_s-a.elapsed_s)*(meters-a.distance_m)/(b.distance_m-a.distance_m);
    }
    return null;
  }
  function subtractPauses(start,end) {
    let pieces=[[start,end]];
    for(const p of pauses) pieces=pieces.flatMap(([a,b]) =>
      p.end_s<=a||p.start_s>=b ? [[a,b]] : [[a,Math.max(a,p.start_s)],[Math.min(b,p.end_s),b]].filter(([s,e])=>e>s));
    return pieces;
  }
  function button(id,time,note) {
    const btn=el(id);btn.disabled=!number(time);btn.dataset.time=number(time)?String(time):'';
    set(id+'-note',note);
  }
  for(const id of ['award-slow','award-pause','award-gap']) listen(el(id),'click',()=> {
    const value=el(id).dataset.time;
    if(value!==''){const t=Number(value);if(number(t))seekTo(t);}
  });
  function update(race, route, watchPauses, rawSplits, heartRate, companionRows=[]) {
    available=true;duration=race.elapsed_s;points=route;pauses=watchPauses;events={};coverage=[];
    simulated=Number(race.synthetic)===1;
    companion=simulated?companionRows.filter(r=>number(r.elapsed_s)&&r.elapsed_s>=0&&r.elapsed_s<=duration).sort((a,b)=>a.elapsed_s-b.elapsed_s):[];
    hr=heartRate.filter(r=>number(r.elapsed_s)&&r.elapsed_s>=0&&r.elapsed_s<=duration&&number(r.bpm)&&r.bpm>0).sort((a,b)=>a.elapsed_s-b.elapsed_s);
    splits=rawSplits.filter(r=>number(r.km)&&number(r.distance_m)&&r.distance_m>0&&number(r.pace_s_km)&&r.pace_s_km>=0).sort((a,b)=>a.km-b.km);
    const intervals=[];let connected=0,cursor=0;gaps=[];
    const push=(a,b,ok)=>{if(b>a){intervals.push({a,b,ok});if(ok)connected+=b-a;else gaps.push(...subtractPauses(a,b));}};
    for(let i=0;i<points.length;i++){
      const p=points[i];
      push(cursor,p.elapsed_s,Boolean(i&&p.segment===points[i-1].segment));cursor=p.elapsed_s;
    }
    push(cursor,duration,false);
    const track=el('award-quality-track');track.replaceChildren();
    // Bound DOM size for long workouts by merging adjacent equivalent intervals; the exact total remains unrounded.
    const blocks=[];for(const i of intervals){const last=blocks[blocks.length-1];if(last&&last.ok===i.ok&&last.b===i.a)last.b=i.b;else blocks.push({...i});}
    if(blocks.length>300){
      const pct=connected/duration*100;for(const [width,ok] of [[pct,true],[100-pct,false]]){const span=document.createElement('span');span.style.width=width+'%';if(!ok)span.classList.add('unconnected');track.appendChild(span);}
    }else for(const b of blocks){const span=document.createElement('span');span.style.width=((b.b-b.a)/duration*100)+'%';if(!b.ok)span.classList.add('unconnected');track.appendChild(span);}
    coverage=blocks.length>300?[{width:connected/duration*100,ok:true},{width:(duration-connected)/duration*100,ok:false}]:blocks.map(b=>({width:(b.b-b.a)/duration*100,ok:b.ok}));
    const quality=points.length>=2?Math.round(connected/duration*100)+'% connected track time':'No connected track';
    set('award-coverage',quality);
    set('award-coverage-note',clock(connected)+' connected / '+clock(duration)+' elapsed. Unconnected includes pauses, gaps and boundaries.');
    track.setAttribute('aria-label',quality+'; '+clock(duration-connected)+' unconnected');
    slow=splits.filter(r=>Number(r.is_partial)===0&&r.distance_m>=999.999).sort((a,b)=>b.pace_s_km-a.pace_s_km||a.km-b.km)[0]||null;
    let t=null, slowNote='No complete split available';
    if(slow) {
      const a=distanceTime((slow.km-1)*1000),b=distanceTime(slow.km*1000);
      slowNote='Km '+slow.km+' · '+clock(slow.pace_s_km)+'/km · climb '+(number(slow.elevation_gain_m)?Math.round(slow.elevation_gain_m)+' m':'unavailable');
      if(number(a)&&number(b)) {
        t=(a+b)/2;events.slow=[a,b];
        const paused=(b-a)-subtractPauses(a,b).reduce((sum,[s,e])=>sum+(e-s),0);
        slowNote+=' · '+clock(Math.max(0,paused))+' watch-paused';
      }
    }
    button('award-slow',t,slowNote);
    const pause=pauses[0];if(pause)events.pause=[pause.start_s,pause.end_s];
    button('award-pause',pause?(pause.start_s+pause.end_s)/2:null,pause?clock(pause.start_s)+'–'+clock(pause.end_s)+' · '+clock(pause.end_s-pause.start_s):'No explicit pause recorded');
    // Select the longest unconnected interval outside explicit watch pauses; no cause is inferred.
    const gap=points.length?gaps.filter(([a,b])=>b-a>0).sort((a,b)=>(b[1]-b[0])-(a[1]-a[0])||a[0]-b[0])[0]:null;
    if(gap)events.gap=gap;
    button('award-gap',gap?(gap[0]+gap[1])/2:null,gap?clock(gap[0])+'–'+clock(gap[1])+' · '+clock(gap[1]-gap[0])+' unconnected':'No separate unconnected interval');
  }
  function render(t, gpsAvailable, positionTime) {
    if(!available)return;current=t;paintTimeline(t);
    const p=gpsAvailable?prior(points,positionTime):null;
    set('award-distance',p?(p.distance_m/1000).toFixed(2)+' km':'—');
    set('award-pace',p&&number(p.pace_s_km)?clock(p.pace_s_km):'—');
    set('award-elevation',p&&number(p.elevation_m)?Math.round(p.elevation_m)+' m':'—');
    set('award-gps-sample',p?'Sample '+clock(p.elapsed_s)+' · '+clock(t-p.elapsed_s)+' old':'No connected GPS at cursor');
    const h=prior(hr,t);
    const valid=h&&t-h.elapsed_s<=30;
    set('award-hr',valid?Math.round(h.bpm)+' bpm':'—');
    set('award-hr-sample',valid?clock(t-h.elapsed_s)+' old · runner only':'No sample in prior 30s');
    const c=prior(companion,t), fresh=c&&t-c.elapsed_s<=30&&simulated;
    set('award-burro-pace',fresh&&number(c.fictional_pace_min_km)?clock(c.fictional_pace_min_km*60):'—');
    set('award-burro-hr',fresh&&number(c.fictional_hr_bpm)?Math.round(c.fictional_hr_bpm):'—');
    set('award-burro-water',fresh&&number(c.fictional_hydration_index)?c.fictional_hydration_index.toFixed(1):'—');
    set('award-companion-note',simulated?'SIMULATED ONLY · unitless hydration index, not physiological hydration. No care decisions.':'NOT MEASURED · no independent animal sensor on the recorded workout.');
    const km=p?Math.ceil(p.distance_m/1000)||1:null;
    set('award-split',p?(splits.some(s=>s.km===km)?'Km '+km:'No split data at cursor'):'GPS unavailable');publish();
  }
  function invalidate() {
    available=false;events={};coverage=[];paintTimeline(0);
    for(const id of ['award-distance','award-pace','award-elevation','award-hr','award-coverage','award-burro-pace','award-burro-hr','award-burro-water'])set(id,'—');
    set('award-companion-note','Query unavailable · no animal data inferred.');set('award-split','Query unavailable');set('award-gps-sample','Query unavailable');set('award-hr-sample','Query unavailable');
    set('award-coverage-note','Query unavailable; refresh or check the data source.');
    el('award-quality-track').replaceChildren();
    for(const id of ['award-slow','award-pause','award-gap'])button(id,null,'Query unavailable');publish(true);
  }
  return {update,render,invalidate,dispose:invalidate};
}
