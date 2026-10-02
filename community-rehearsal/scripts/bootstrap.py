import json
import math
import sqlite3
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from burro.watch import watch_path
from burro.telemetry import connect


def bootstrap():
    db=watch_path(False)
    with sqlite3.connect(db) as conn:
        conn.executescript('''
          CREATE TABLE IF NOT EXISTS workout_statistics (metric_type TEXT PRIMARY KEY, label TEXT,
            unit TEXT, average REAL, minimum REAL, maximum REAL, total REAL, provenance TEXT);
          CREATE TABLE IF NOT EXISTS sensor_samples (metric_type TEXT, elapsed_s REAL, end_elapsed_s REAL,
            value REAL, unit TEXT, source TEXT);
        ''')
        if not conn.execute("SELECT count(*) FROM workout_statistics").fetchone()[0]:
            conn.row_factory=sqlite3.Row
            race=dict(conn.execute("SELECT * FROM race").fetchone())
            hr=conn.execute("SELECT min(bpm), avg(bpm), max(bpm) FROM heart_rate").fetchone()
            fixtures=[("RunningPower","Running Power","W",140,70,260,None),
                ("RunningGroundContactTime","Running Ground Contact Time","ms",270,230,310,None),
                ("RunningVerticalOscillation","Running Vertical Oscillation","cm",8.5,7,10,None),
                ("RunningStrideLength","Running Stride Length","m",1,0.7,1.3,None),
                ("RunningSpeed","Running Speed","mi/hr",4.2,1,8,None),
                ("StepCount","Step Count","count",None,None,None,12000),
                ("ActiveEnergyBurned","Active Energy Burned","Cal",None,None,None,race["energy_kcal"]),
                ("BasalEnergyBurned","Basal Energy Burned","Cal",None,None,None,130),
                ("DistanceWalkingRunning","Distance Walking Running","mi",None,None,None,race["recorded_distance_m"]/1609.344),
                ("HeartRate","Heart Rate","count/min",hr[1],hr[0],hr[2],None)]
            for code,name,unit,mean,low,high,total in fixtures:
                kind="HKQuantityTypeIdentifier"+code
                conn.execute("INSERT INTO workout_statistics VALUES (?,?,?,?,?,?,?,?)",(kind,name,unit,mean,low,high,total,"Fictional preview"))
                if code=="HeartRate":
                    for sample in conn.execute("SELECT elapsed_s,bpm FROM heart_rate").fetchall():
                        conn.execute("INSERT INTO sensor_samples VALUES (?,?,?,?,?,?)",(kind,sample[0],sample[0],sample[1],unit,"Fictional preview"))
                    continue
                ticks=list(range(0,int(race["elapsed_s"]),30))
                for t in ticks:
                    value=mean*(1+.07*math.sin(t/190)) if mean else total/len(ticks)
                    conn.execute("INSERT INTO sensor_samples VALUES (?,?,?,?,?,?)",(kind,t,min(race["elapsed_s"],t+30),value,unit,"Fictional preview"))
    with connect():pass


if __name__=="__main__":
    bootstrap()
    print("Fictional public workout and local observability storage ready.")
