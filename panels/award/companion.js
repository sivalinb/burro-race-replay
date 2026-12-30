// Pure demonstration telemetry: the SQL returns zero rows for real workouts.
// The synthetic score is unitless, not physiological hydration or a decision threshold.
const frames=context.panel.data.series.find(s=>s.refId==='G3')?.fields||[];
const v=n=>frames.find(f=>f.name===n)?.values;
const get=(a,i)=>typeof a?.get==='function'?a.get(i):a?.[i];
const times=v('elapsed_s');
const finite=x=>typeof x==='number'&&Number.isFinite(x);
const metrics=[
 {key:'fictional_pace_min_km',name:'Simulated burro pace · min/km',color:'#a6cbff'},
 {key:'fictional_hr_bpm',name:'Simulated burro HR · bpm',color:'#f0a3b8'},
 {key:'fictional_hydration_index',name:'Imaginary hydration index · unitless',color:'#c5b9ee'}
];
const data=metrics.map(m=>Array.from({length:times?.length||0},(_,i)=>{
 const t=get(times,i),n=get(v(m.key),i);return [finite(t)?t/60:null,finite(n)?n:null];
}).filter(row=>row[0]!==null));
const empty=!times?.length;
return {
 backgroundColor:'transparent',textStyle:{fontFamily:'Avenir Next, Georgia, serif',color:'#f1f5f9',fontSize:12},
 title:[
  {text:'The unmeasured teammate',subtext:empty?'No burro telemetry was recorded.':'SIMULATED ONLY · invented values, not Miles’s readings or welfare thresholds.',left:14,top:10,textStyle:{fontFamily:'Avenir Next, Georgia, serif',fontSize:22,fontWeight:'normal',color:'#f1f5f9'},subtextStyle:{fontFamily:'Helvetica Neue, Arial, sans-serif',color:'#e9bd98',fontSize:10}},
  ...metrics.map((m,i)=>({text:m.name,left:14,top:['14%','43%','72%'][i],textStyle:{fontFamily:'Avenir Next, Georgia, serif',fontSize:12,fontWeight:'normal',color:m.color}}))
 ],
 grid:[{left:58,right:22,top:'18%',height:'19%'},{left:58,right:22,top:'47%',height:'19%'},{left:58,right:22,top:'76%',height:'15%'}],
 xAxis:metrics.map((m,i)=>({type:'value',gridIndex:i,min:0,max:times?.length?data[0].reduce((max,r)=>Math.max(max,r[0]),0):'dataMax',axisLabel:{show:i===2,color:'#bec6d0',formatter:x=>Math.round(x)+'m'},axisLine:{lineStyle:{color:'#353b45'}},splitLine:{show:true,lineStyle:{type:'dotted',color:'#2d323a'}}})),
 yAxis:metrics.map((m,i)=>({type:'value',gridIndex:i,axisLabel:{color:'#bec6d0'},splitLine:{lineStyle:{type:'dotted',color:'#2d323a'}},scale:i!==2,...(i===2?{min:0,max:100}:{})})),
 axisPointer:{link:[{xAxisIndex:'all'}]},
 tooltip:{trigger:'axis',backgroundColor:'#181b21',borderColor:'#353b45',textStyle:{color:'#f1f5f9'},formatter:items=>items.map(it=>it.seriesName+'<br/>'+((it.value?.[1]===null||it.value?.[1]===undefined)?'Unavailable':it.value[1].toFixed(1))).join('<br/>')},
 series:metrics.map((m,i)=>({name:m.name,type:'line',xAxisIndex:i,yAxisIndex:i,showSymbol:false,connectNulls:false,data:data[i],lineStyle:{color:m.color,width:2},itemStyle:{color:m.color}})),
 graphic:empty?[{type:'text',left:'center',top:'middle',style:{text:'No independent animal sensor was used.',fill:'#e9bd98',font:'16px Georgia'}}]:[],
 animation:false
};
