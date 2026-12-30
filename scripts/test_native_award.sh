#!/usr/bin/env bash
# Isolated Grafana integration check using *only* generated fictional data.
set -euo pipefail
cd "$(dirname "$0")/.."
stage="$(mktemp -d)"
name="burro-award-ci-$(date +%s)-$$"
cleanup() {
  if docker container inspect "$name" >/dev/null 2>&1; then
    docker rm -f "$name" >/dev/null || true
  fi
  rm -rf "$stage"
}
trap cleanup EXIT
chmod 755 "$stage"
python3 scripts/make_demo.py --variant award-gap --db "$stage/award.sqlite"
python3 scripts/make_demo.py --db "$stage/original.sqlite"
# Only the two generated files are mounted and made readable by container UID 472.
chmod 644 "$stage/"*.sqlite
python3 scripts/build_dashboard.py
python3 scripts/build_dashboard.py --edition award
export GRAFANA_USER=admin
export GRAFANA_PASSWORD="$(python3 -c 'import secrets;print(secrets.token_hex(24))')"
docker run -d --name "$name" -p 127.0.0.1::3000 \
  --mount "type=bind,source=$stage,target=/var/lib/burro,readonly" \
  -e "GF_SECURITY_ADMIN_PASSWORD=$GRAFANA_PASSWORD" \
  -e GF_ANALYTICS_REPORTING_ENABLED=false -e GF_ANALYTICS_CHECK_FOR_UPDATES=false \
  -e 'GF_PLUGINS_PREINSTALL_SYNC=gapit-htmlgraphics-panel@2.2.3,frser-sqlite-datasource@4.0.6,marcusolsson-dynamictext-panel@6.2.0,volkovlabs-echarts-panel@7.2.2' \
  grafana/grafana:12.1.1 >/dev/null
export GRAFANA_URL="http://$(docker port "$name" 3000/tcp | head -n1)"
python3 - <<'PY'
import json, os, time, urllib.request, base64
auth=base64.b64encode(f"{os.environ['GRAFANA_USER']}:{os.environ['GRAFANA_PASSWORD']}".encode()).decode()
expected={'gapit-htmlgraphics-panel':'2.2.3','frser-sqlite-datasource':'4.0.6','marcusolsson-dynamictext-panel':'6.2.0','volkovlabs-echarts-panel':'7.2.2'}
for _ in range(90):
    try:
        request=urllib.request.Request(os.environ['GRAFANA_URL']+'/api/plugins',headers={'Authorization':'Basic '+auth})
        with urllib.request.urlopen(request,timeout=4) as response:
            installed={p['id']:p.get('info',{}).get('version') for p in json.load(response)}
        if all(installed.get(k)==v for k,v in expected.items()):
            print('PASS: all four pinned official Grafana plugins available')
            break
    except (OSError, ValueError, KeyError):
        pass
    time.sleep(3)
else:
    raise SystemExit('Timed out waiting for pinned Grafana plugins')
PY
if ! python3 scripts/install_grafana.py --db /var/lib/burro/original.sqlite || \
   ! python3 scripts/install_grafana.py --edition award --db /var/lib/burro/award.sqlite; then
  docker logs --tail 80 "$name" >&2
  exit 1
fi
python3 - <<'PY'
import base64,json,os,urllib.request
auth=base64.b64encode(f"{os.environ['GRAFANA_USER']}:{os.environ['GRAFANA_PASSWORD']}".encode()).decode()
def get(path):
    req=urllib.request.Request(os.environ['GRAFANA_URL']+path,headers={'Authorization':'Basic '+auth})
    with urllib.request.urlopen(req,timeout=15) as response:return json.load(response)
orig=get('/api/dashboards/uid/burro-race-replay')['dashboard']
award=get('/api/dashboards/uid/burro-race-golden-grot')['dashboard']
assert len(orig['panels'])==11
assert len(award['panels'])==19
for uid,path in [('burro-race-sqlite','original'),('burro-race-award-sqlite','award')]:
    ds=get('/api/datasources/uid/'+uid)
    assert ds['type']=='frser-sqlite-datasource' and ds['jsonData']['path']==f'/var/lib/burro/{path}.sqlite'
    assert ds['jsonData']['pathOptions']=='mode=ro' and ds['jsonData']['attachLimit']==0
print('PASS: native API, all dashboard queries, both saved dashboards and separate read-only SQLite sources')
PY
