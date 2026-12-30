// Independent panels consume only the map's current, derived display snapshot.
// No storage, network requests, or cross-tab broadcast. Clean up on unmount.
if(htmlNode.__awardSyncCleanup)htmlNode.__awardSyncCleanup();
(()=>{
 const c=htmlGraphics.customProperties?.replayChannel;
 if(typeof c!=='string'||!c.startsWith('burro-grot:'))return;
 const get=id=>htmlNode.getElementById(id);
 const keys=['slow','pause','gap'];
 const apply=e=>{
   const d=e.detail;if(!d||typeof d!=='object')return;
   for(const [id,value] of Object.entries(d.fields||{})){const el=get(id);if(el&&typeof value==='string')el.textContent=value;}
   for(const k of keys){const button=get('award-'+k);if(button)button.disabled=!d.available||d.buttons?.[k]?.disabled!==false;
     const band=get('award-band-'+k),r=d.events?.[k];if(band){band.hidden=!d.available||!Array.isArray(r)||!Number.isFinite(d.duration)||d.duration<=0;
       if(!band.hidden&&Number.isFinite(r[0])&&Number.isFinite(r[1])){band.style.left=Math.max(0,Math.min(100,r[0]/d.duration*100))+'%';band.style.width=Math.max(0,Math.min(100,(r[1]-r[0])/d.duration*100))+'%';}
     }
   }
   const grid=get('award-event-grid');if(grid)grid.style.setProperty('--event-cursor',d.available&&d.duration>0?Math.max(0,Math.min(100,d.current/d.duration*100))+'%':'0%');
   const track=get('award-quality-track');if(track){track.replaceChildren();for(const b of (d.coverage||[])){if(!Number.isFinite(b.width)||b.width<0)continue;const span=document.createElement('span');span.style.width=b.width+'%';if(!b.ok)span.classList.add('unconnected');track.appendChild(span);}
      track.setAttribute('aria-label',d.fields?.['award-coverage']||'Replay unavailable');}
 };
 const bindings=[];for(const key of keys){const b=get('award-'+key);if(b){const fn=()=>window.dispatchEvent(new CustomEvent(c+':seek',{detail:{key}}));b.addEventListener('click',fn);bindings.push([b,fn]);}}
 const request=()=>window.dispatchEvent(new CustomEvent(c+':request'));
 window.addEventListener(c+':snapshot',apply);
 function cleanup(){window.removeEventListener(c+':snapshot',apply);for(const [b,fn] of bindings)b.removeEventListener('click',fn);htmlNode.removeEventListener('panelwillunmount',cleanup);if(htmlNode.__awardSyncCleanup===cleanup)delete htmlNode.__awardSyncCleanup;if(htmlNode.__awardSyncRequest===request)delete htmlNode.__awardSyncRequest;}
 htmlNode.__awardSyncCleanup=cleanup;htmlNode.__awardSyncRequest=request;htmlNode.addEventListener('panelwillunmount',cleanup);request();
})();
