"""Launch the local Streamlit story, read-only telemetry API and optional Grafana."""
import argparse
import json
import os
import secrets
import signal
import socket
import subprocess
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def provision(grafana_home, plugins):
    state=ROOT/"runtime/grafana"
    for p in [state/"data",state/"logs",state/"provisioning/datasources",state/"provisioning/dashboards"]:p.mkdir(parents=True,exist_ok=True)
    sources=[]
    for uid,name,path in [("burro-watch-sqlite","Private Apple Watch",ROOT/"private/workout.sqlite"),
        ("burro-public-sqlite","Fictional public workout",ROOT/"runtime/demo-workout.sqlite"),
        ("burro-ops-sqlite","Rehearsal telemetry",ROOT/"runtime/observatory.sqlite")]:
        if path.exists():sources.append({"name":name,"uid":uid,"type":"frser-sqlite-datasource","access":"proxy","jsonData":{"path":str(path),"pathOptions":"mode=ro","attachLimit":0},"editable":False})
    (state/"provisioning/datasources/burro.yaml").write_text(json.dumps({"apiVersion":1,"datasources":sources}))
    (state/"provisioning/dashboards/burro.yaml").write_text(json.dumps({"apiVersion":1,"providers":[{"name":"Burro Community","folder":"Siva & Miles","type":"file","options":{"path":str(ROOT/"grafana")}}]}))
    config=state/"grafana.ini"
    if not config.exists():
        config.write_text(f'''[paths]
data = {state/'data'}
logs = {state/'logs'}
plugins = {plugins}
provisioning = {state/'provisioning'}
[server]
http_addr = 127.0.0.1
http_port = 3047
[security]
admin_user = rehearsal-admin
admin_password = {secrets.token_urlsafe(28)}
allow_embedding = true
[auth.anonymous]
enabled = true
org_role = Viewer
[analytics]
reporting_enabled = false
check_for_updates = false
check_for_plugin_updates = false
[plugins]
preinstall_disabled = true
[users]
default_theme = dark
[unified_alerting]
enabled = false
[log]
mode = console
level = warn
''')
        config.chmod(0o600)
    else:
        config.write_text(config.read_text().replace("http_port = 3030", "http_port = 3047"))
    return config


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--grafana-home")
    parser.add_argument("--plugins")
    parser.add_argument("--public-preview",action="store_true")
    parser.add_argument("--port",type=int,default=8517)
    args=parser.parse_args()
    if args.grafana_home and not args.plugins:
        raise SystemExit("Provide the installed SQLite and HTML Graphics plugin directory")
    sys.path.insert(0,str(ROOT/"scripts"))
    from bootstrap import bootstrap
    bootstrap()
    for port in [args.port,8797]+([args.port+1] if args.public_preview else [])+([3047] if args.grafana_home else []):
        with socket.socket() as probe:
            try:probe.bind(("127.0.0.1",port))
            except OSError:raise SystemExit(f"Port {port} is occupied; no services were changed.")
    processes=[]
    def launch(command,name,env=None):
        log=(ROOT/f"runtime/{name}.log").open("a")
        process=subprocess.Popen(command,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
        processes.append(process)
        (ROOT/"runtime/processes.json").write_text(json.dumps({"launcher":os.getpid(),"children":[p.pid for p in processes]}))
        return process
    launch([sys.executable,"-m","streamlit","run","app.py",f"--server.port={args.port}","--server.address=127.0.0.1"],"streamlit")
    launch([sys.executable,"-m","uvicorn","burro.service:app","--host","127.0.0.1","--port","8797"],"telemetry")
    if args.public_preview:
        env=dict(os.environ,BURRO_PUBLIC_MODE="1")
        env.pop("OPENAI_API_KEY",None);env.pop("BURRO_OPENAI_KEY_FILE",None)
        env.pop("MISTRAL_API_KEY",None);env.pop("BURRO_MISTRAL_KEY_FILE",None)
        env.pop("FIREWORKS_API_KEY",None);env.pop("BURRO_FIREWORKS_KEY_FILE",None)
        launch([sys.executable,"-m","streamlit","run","app.py",f"--server.port={args.port+1}","--server.address=127.0.0.1"],"public-preview",env)
    if args.grafana_home:
        from build_community_dashboards import build_all
        build_all()
        home=Path(args.grafana_home).resolve();config=provision(home,Path(args.plugins).resolve())
        launch([str(home/"bin/grafana"),"server","--homepath",str(home),"--config",str(config)],"grafana")
    def stop(*_):
        for p in processes:
            if p.poll() is None:p.terminate()
        for p in processes:
            try:p.wait(timeout=10)
            except subprocess.TimeoutExpired:p.kill()
        raise SystemExit(0)
    signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
    print(f"Streamlit: http://127.0.0.1:{args.port} · telemetry: http://127.0.0.1:8797/metrics",flush=True)
    if args.grafana_home:print("Grafana: http://127.0.0.1:3047",flush=True)
    if args.public_preview:print(f"Isolated public recording preview: http://127.0.0.1:{args.port+1}",flush=True)
    try:
        processes[0].wait()
    finally:
        stop()


if __name__=="__main__":main()
