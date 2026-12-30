// Business Charts (Apache ECharts) scatter: compare measured split pace and climb.
// No unavailable value becomes 0. Partial distance remains visibly distinct.
const fields = context.panel.data.series.find(s => s.refId === 'G2')?.fields || [];
const values = name => fields.find(f => f.name === name)?.values;
const at = (v,i) => typeof v?.get === 'function' ? v.get(i) : v?.[i];
const valid = n => typeof n === 'number' && Number.isFinite(n);
const km = values('km'), rows = [];
for(let i=0;i<(km?.length || 0);i++) {
  const id=at(km,i), climb=at(values('elevation_gain_m'),i), pace=at(values('pace_s_km'),i);
  if(!valid(id)||!valid(climb)||!valid(pace))continue;
  const partial=at(values('is_partial'),i)===1, hr=at(values('avg_hr_bpm'),i), distance=at(values('distance_m'),i);
  rows.push({name:'Km '+id+(partial?' (partial)':''),value:[climb,pace/60,id,valid(hr)?hr:null,valid(distance)?distance:null],partial});
}
const full=rows.filter(r=>!r.partial), partial=rows.filter(r=>r.partial);
const slow=full.reduce((best,row)=>!best||row.value[1]>best.value[1]||row.value[1]===best.value[1]&&row.value[2]<best.value[2]?row:best,null);
const item=(row)=>({...row,itemStyle:{color:row===slow?'#ffb77f':row.partial?'#e9bd98':'#a6cbff',borderColor:'#14202f',borderWidth:1.5}});
const displayPace=p=>{const seconds=Math.round(p*60);return Math.floor(seconds/60)+':'+String(seconds%60).padStart(2,'0');};
return {
  backgroundColor:'transparent',
  textStyle:{fontFamily:'Avenir Next, Georgia, serif',color:'#f1f5f9',fontSize:13},
  title:{text:'The split fingerprint',subtext:'Pace vs. positive climb · recorded GPS-derived splits. Slower is higher; orange marks the slowest full split.',left:16,top:12,textStyle:{fontFamily:'Avenir Next, Georgia, serif',fontWeight:'normal',fontSize:24,color:'#f1f5f9'},subtextStyle:{color:'#bec6d0',fontFamily:'Helvetica Neue, Arial, sans-serif',fontSize:11}},
  legend:{data:['Full kilometer','Partial split'],right:16,top:15,textStyle:{color:'#f1f5f9',fontSize:11}},
  tooltip:{trigger:'item',backgroundColor:'#181b21',borderColor:'#353b45',textStyle:{color:'#f1f5f9'},formatter:({data})=>{if(!data?.value)return '';const v=data.value;return 'Km '+v[2]+(data.partial?' · partial':'')+'<br/>Pace '+displayPace(v[1])+'/km<br/>Climb '+v[0].toFixed(1)+' m<br/>Runner mean HR '+(v[3]===null?'unavailable':Math.round(v[3])+' bpm')+'<br/>Distance '+(v[4]===null?'unavailable':(v[4]/1000).toFixed(3)+' km');}},
  grid:{left:72,right:34,top:84,bottom:52},
  xAxis:{type:'value',min:0,name:'Positive climb (m)',nameLocation:'middle',nameGap:30,axisLine:{lineStyle:{color:'#353b45'}},splitLine:{lineStyle:{color:'#2d323a',type:'dotted'}},axisLabel:{color:'#bec6d0'}},
  yAxis:{type:'value',name:'Elapsed min/km',nameLocation:'middle',nameGap:48,axisLine:{lineStyle:{color:'#353b45'}},splitLine:{lineStyle:{color:'#2d323a',type:'dotted'}},axisLabel:{color:'#bec6d0',formatter:v=>displayPace(v)}},
  series:[
    {name:'Full kilometer',type:'scatter',symbol:'circle',symbolSize:20,itemStyle:{color:'#a6cbff'},data:full.map(item),label:{show:true,position:'top',formatter:p=>String(p.value[2]),color:'#f1f5f9',fontFamily:'Helvetica Neue, Arial, sans-serif'},labelLayout:{hideOverlap:true}},
    {name:'Partial split',type:'scatter',symbol:'diamond',symbolSize:19,itemStyle:{color:'#e9bd98'},data:partial.map(item),label:{show:true,position:'top',formatter:p=>String(p.value[2])+'*',color:'#e9bd98',fontFamily:'Helvetica Neue, Arial, sans-serif'}}
  ],
  graphic:rows.length===0?[{type:'text',left:'center',top:'middle',style:{text:'No splits with both pace and climb available',fill:'#bec6d0',font:'16px Georgia'}}]:[],
  animation:false
};
