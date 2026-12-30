#!/usr/bin/env python3
"""Build a standalone, offline fictional preview of the award's Grafana replay panel.

This is a browser harness using the exact panel code and SQLite query results, not a
Grafana server. It refuses real workouts and regenerates its own fictional fixtures.
"""
import argparse
import json
from pathlib import Path
import sqlite3
import tempfile

from build_dashboard import build
from import_workout import write_database
from make_demo import demo_data


def safe_json(obj):
    # Escape HTML/script delimiters without altering data at runtime.
    return json.dumps(obj, ensure_ascii=True, separators=(',', ':')).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')


def make_frames(connection, targets):
    series = []
    for target in targets:
        cur = connection.execute(target['queryText'])
        rows = cur.fetchall()
        fields = [item[0] for item in cur.description]
        series.append({'refId': target['refId'], 'length': len(rows),
                       'fields': [{'name': name, 'values': [row[i] for row in rows]} for i,name in enumerate(fields)]})
    return {'state': 'Done', 'series': series}


def make_preview():
    dashboard = json.loads(build('award'))
    panel = next(p for p in dashboard['panels'] if p['type']=='gapit-htmlgraphics-panel')
    options = panel['options']
    scenarios = {}
    with tempfile.TemporaryDirectory() as temp:
        for name in ('classic', 'award-gap'):
            path = Path(temp) / (name + '.sqlite')
            write_database(path, demo_data(name))
            with sqlite3.connect(f'file:{path}?mode=ro', uri=True) as connection:
                assert connection.execute('SELECT synthetic FROM race').fetchall() == [(1,)]
                scenarios[name] = make_frames(connection, panel['targets'])
    shell = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Siva &amp; Miles | Golden Grot replay preview</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#111217;color:#f1f5f9;font:15px "Gill Sans","Trebuchet MS",Arial,sans-serif}main#shell{max-width:1440px;margin:auto;padding:20px 24px}header#preview-header{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;margin-bottom:14px}.identity{font-size:12px;letter-spacing:1.2px;color:#caa46d}.identity strong{display:block;font:500 25px Georgia,serif;color:#eadfc4;letter-spacing:0;margin-top:3px}label{font-size:12px;color:#b7ca96}select{background:#25271f;color:#eadfc4;border:1px solid #625743;padding:8px;border-radius:0}#preview-note{color:#b5ac93;font-size:12px;margin:12px 0;line-height:1.5}#panel{display:block}a{color:#d9b982}@media(max-width:760px){main#shell{padding:12px}header#preview-header{display:block}label{display:block;margin-top:12px}}
</style></head>
<body><main id="shell"><header id="preview-header"><div class="identity">FIELD NOTES / NO. 01 · FICTIONAL DEMO<strong>A day on the trail.</strong></div><label for="scenario">Choose a sample workout <select id="scenario"><option value="award-gap">Signal-gap replay</option><option value="classic">Classic trail replay</option></select></label></header>
<div id="panel"></div><p id="preview-note">Offline preview of the actual Grafana replay panel using generated SQLite fixture data. This is not a running Grafana server. In Grafana, Business Text, two Business Charts, four separate synchronized replay panels and ten built-in analysis panels appear in the Grafana edition; original workout records remain local. <a href="https://github.com/sivalinb/burro-race-replay">Source project</a>.</p></main>
<script>
const cases=__FRAMES__, props=__PROPS__, panelHtml=__HTML__, panelCSS=__CSS__;
const shadow=document.getElementById('panel').attachShadow({mode:'open'});
shadow.innerHTML='<style>'+panelCSS+'</style>'+panelHtml;
const htmlNode=shadow;
const htmlGraphics={data:cases['award-gap'],customProperties:props};
__CODE__
document.getElementById('scenario').addEventListener('change',e=>{htmlGraphics.data=cases[e.target.value];htmlNode.__burroUpdate(htmlGraphics.data);});
</script></body></html>"""
    # A single substitution pass avoids replacement tokens inside inlined assets.
    replacements={'__FRAMES__': safe_json(scenarios), '__PROPS__': safe_json(json.loads(options['codeData'])),
                  '__HTML__': safe_json(options['html'].replace('class="award-controller" hidden','class="award-controller"')), '__CSS__': safe_json(options['css']+'\n'+(Path(__file__).resolve().parents[1]/'panels/award/panel-cards.css').read_text()+'\n'+(Path(__file__).resolve().parents[1]/'panels/award/stat-cards.css').read_text()),
                  '__CODE__': options['onInit'].replace('</script', '<\\/script')}
    import re
    return re.sub('|'.join(replacements), lambda m: replacements[m.group()], shell)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', default='runtime/golden-grot-preview.html')
    args=parser.parse_args()
    path=Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(make_preview(), encoding='utf-8')
    print(f'Built fictional-only preview: {path}')


if __name__ == '__main__':
    main()
