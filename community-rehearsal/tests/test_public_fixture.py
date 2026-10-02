"""The public metrics must agree with the fictional replay they describe."""
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import bootstrap as module
from import_workout import write_database
from make_demo import demo_data

def test_fixture_energy_and_hr_match_replay(tmp_path,monkeypatch):
    path=write_database(tmp_path/"demo.sqlite",demo_data(),False)
    monkeypatch.setattr(module,"watch_path",lambda _:path)
    module.bootstrap()
    with sqlite3.connect(path) as conn:
        energy=conn.execute("SELECT energy_kcal FROM race").fetchone()[0]
        stats=conn.execute("SELECT total FROM workout_statistics WHERE label='Active Energy Burned'").fetchone()[0]
        samples=conn.execute("SELECT sum(value) FROM sensor_samples WHERE metric_type='HKQuantityTypeIdentifierActiveEnergyBurned'").fetchone()[0]
        hr=conn.execute("SELECT avg(bpm) FROM heart_rate").fetchone()[0]
        avg=conn.execute("SELECT average FROM workout_statistics WHERE label='Heart Rate'").fetchone()[0]
        assert energy==stats
        assert abs(samples-energy)<1e-8
        assert abs(hr-avg)<1e-8
