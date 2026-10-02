import json
import sqlite3
from pathlib import Path
import build_dashboard as base

ROOT=Path(__file__).resolve().parents[1]


def sql_panel(pid,title,sql,uid,x,y,w,h,kind="timeseries",unit="none"):
    source={"type":"frser-sqlite-datasource","uid":uid}
    timeseries=kind=="timeseries"
    p={"id":pid,"title":title,"type":kind,"gridPos":{"x":x,"y":y,"w":w,"h":h},"datasource":source,
       "targets":[{"refId":f"X{pid}","datasource":source,"queryType":"time series" if timeseries else "table",
          "rawQueryText":sql,"queryText":sql,"timeColumns":["time"] if timeseries else []}],
       "fieldConfig":{"defaults":{"unit":unit,"noValue":"—","color":{"mode":"fixed","fixedColor":"#7DCDB2"}},"overrides":[]},
       "options":{"legend":{"showLegend":False},"tooltip":{"mode":"multi"}}}
    if kind=="stat":p["options"]={"reduceOptions":{"calcs":["lastNotNull"],"values":False},"colorMode":"value","graphMode":"none","textMode":"auto"}
    if timeseries:p["fieldConfig"]["defaults"]["custom"]={"drawStyle":"line","lineWidth":2,"fillOpacity":10,"spanNulls":False}
    if kind=="table":p["options"]={"showHeader":True,"cellHeight":"sm"}
    return p


def build_watch(uid,source_uid,synthetic=False):
    base.SOURCE={"type":"frser-sqlite-datasource","uid":source_uid}
    dash=json.loads(base.build())
    dash.update(uid=uid,title="Siva & Miles · "+("PUBLIC FICTIONAL PREVIEW" if synthetic else "PRIVATE Apple Watch complete workout"),id=None,version=1)
    path=ROOT/("runtime/demo-workout.sqlite" if synthetic else "private/workout.sqlite")
    if path.exists():
        with sqlite3.connect(f"file:{path}?mode=ro",uri=True) as conn:
            start,end=conn.execute("SELECT start_time,end_time FROM race").fetchone()
        dash["time"]={"from":start,"to":end}
    for p in dash["panels"]:
        if p["type"]=="gapit-htmlgraphics-panel":p["gridPos"]["y"]=73
        elif p["type"]=="geomap":p["gridPos"]["y"]=57
        elif p["type"] in {"table","barchart"}:p["gridPos"]["y"]=35
        def replace(v):
            if isinstance(v,dict):
                for k,x in v.items():
                    if k=="uid" and x=="burro-race-sqlite":v[k]=source_uid
                    else:replace(x)
            elif isinstance(v,list):
                for x in v:replace(x)
        replace(p)
    metrics=[("StepCount","Steps exported","total","count"),("RunningPower","Running power","average","watt"),
        ("RunningGroundContactTime","Ground contact","average","suffix:ms"),("RunningStrideLength","Stride length","average","lengthm"),
        ("RunningVerticalOscillation","Vertical oscillation","average","suffix:cm"),("BasalEnergyBurned","Resting energy","total","suffix:kcal")]
    for i,(code,title,field,unit) in enumerate(metrics):
        sql=f"SELECT {field} AS value FROM workout_statistics WHERE metric_type='HKQuantityTypeIdentifier{code}'"
        dash["panels"].append(sql_panel(201+i,title,sql,source_uid,i*4,14,4,5,"stat",unit))
    timelines=[("RunningPower","Running power · recorded samples","watt"),
        ("RunningGroundContactTime","Ground contact · recorded samples","suffix:ms"),
        ("RunningStrideLength","Stride length · recorded samples","lengthm"),
        ("RunningSpeed","Running speed · recorded samples","suffix:mi/h"),
        ("RunningVerticalOscillation","Vertical oscillation · recorded samples","suffix:cm"),
        ("ActiveEnergyBurned","Active energy · per sample interval","suffix:kcal")]
    for i,(code,title,unit) in enumerate(timelines):
        sql=f"SELECT r.started_at_epoch_s+s.elapsed_s AS time, s.value AS value FROM sensor_samples s CROSS JOIN race r WHERE metric_type='HKQuantityTypeIdentifier{code}' ORDER BY s.elapsed_s"
        dash["panels"].append(sql_panel(220+i,title,sql,source_uid,(i%3)*8,19+(i//3)*8,8,8,"timeseries",unit))
    sql='SELECT label AS "Metric", unit AS "Export unit", average AS "Average", minimum AS "Minimum", maximum AS "Maximum", total AS "Total", provenance AS "Provenance" FROM workout_statistics ORDER BY label'
    dash["panels"].append(sql_panel(240,"All 10 exported workout metrics · missing values stay blank",sql,source_uid,0,45,24,12,"table"))
    dash["tags"]=["burro-community","fictional" if synthetic else "private-watch"]
    dash["panels"]=sorted(dash["panels"],key=lambda p:(p["gridPos"]["y"],p["gridPos"]["x"]))
    for panel in dash["panels"]:panel["gridPos"]["y"]+=2
    banner="PUBLIC SIMULATION · Fictional course and readings · actual workout remains local" if synthetic else "PRIVATE REAL WORKOUT · Apple Watch records the runner · animal welfare requires observation"
    dash["panels"].insert(0,{"id":98,"type":"text","title":"Data provenance","gridPos":{"x":0,"y":0,"w":24,"h":2},"options":{"mode":"markdown","content":"**"+banner+"**"}})
    return dash


def build_ops():
    uid="burro-ops-sqlite"
    panels=[]
    for i,(title,field,policy) in enumerate([("Before · false closures","false_closures","before_repair"),
        ("After · false closures","false_closures","after_repair"),("Latest repaired cases","cases","after_repair"),
        ("AI candidates · schema valid","accepted",None)]):
        sql=f"SELECT {field} AS value FROM runs WHERE policy='{policy}' ORDER BY created_ms DESC LIMIT 1" if policy else "SELECT accepted AS value FROM ai_runs ORDER BY created_ms DESC LIMIT 1"
        panels.append(sql_panel(300+i,title,sql,uid,i*6,0,6,5,"stat"))
    panels.append(sql_panel(310,"Evaluation runs · measured outcomes","SELECT policy,cases,mismatches,false_closures,duration_ms FROM runs ORDER BY created_ms DESC",uid,0,5,12,12,"table"))
    panels.append(sql_panel(311,"AI usage · observed tokens and latency","SELECT provider,model,input_tokens,output_tokens,duration_ms,accepted FROM ai_runs ORDER BY created_ms DESC",uid,12,5,12,12,"table"))
    panels.append(sql_panel(312,"OpenTelemetry traces · sanitized attributes","SELECT trace_id,name,duration_ms,status,attributes_json FROM spans ORDER BY started_ms DESC LIMIT 150",uid,0,17,24,17,"table"))
    return {"uid":"burro-community-ops","title":"Burro community · Evals and AI observability","schemaVersion":41,"version":1,"panels":panels,"tags":["burro-community","observability"],"time":{"from":"now-6h","to":"now"},"refresh":"10s"}


def build_all():
    for uid,source,synthetic in [("burro-community-watch","burro-watch-sqlite",False),("burro-community-public","burro-public-sqlite",True)]:
        (ROOT/f"grafana/{uid}.json").write_text(json.dumps(build_watch(uid,source,synthetic),indent=2))
    (ROOT/"grafana/burro-community-ops.json").write_text(json.dumps(build_ops(),indent=2))


if __name__=="__main__":
    build_all()
    print("Built private-watch, public-fictional and rehearsal-observability dashboards.")
