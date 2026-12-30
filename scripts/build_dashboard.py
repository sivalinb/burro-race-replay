"""Build an importable Grafana dashboard with the local portrait embedded once."""
import argparse
import base64
import json
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = {'type': 'frser-sqlite-datasource', 'uid': 'burro-race-sqlite'}
AWARD_UID = 'burro-race-golden-grot'
AWARD_SOURCE_UID = 'burro-race-award-sqlite'
AWARD_PLUGIN_VERSIONS = {'marcusolsson-dynamictext-panel': '6.2.0', 'volkovlabs-echarts-panel': '7.2.2'}


def query(ref, sql, timeseries=False, time_column=False):
    return {'refId': ref, 'datasource': dict(SOURCE), 'queryType': 'time series' if timeseries else 'table',
            'rawQueryText': sql, 'queryText': sql, 'timeColumns': ['time'] if timeseries or time_column else []}


def native_panels():
    """Built-in Grafana panels; all measurements remain in the local SQLite source."""
    panels = []

    def panel(ref, kind, title, sql, x, y, width, height, unit='none', decimals=1, color='#BFE1C1', description='', timeseries=False):
        item = {'id': 100 + int(ref[1:]), 'title': title, 'type': kind, 'pluginVersion': '12.1.1',
                'description': description, 'gridPos': {'x': x, 'y': y, 'w': width, 'h': height},
                'datasource': dict(SOURCE), 'targets': [query(ref, sql, timeseries=timeseries)],
                'fieldConfig': {'defaults': {'unit': unit, 'decimals': decimals, 'noValue': '—',
                                             'color': {'mode': 'fixed', 'fixedColor': color}}, 'overrides': []},
                'options': {}}
        panels.append(item)
        return item

    stat_specs = [
        ('N1', 'Distance · Watch & GPS', 'SELECT recorded_distance_m / 1000.0 AS "Watch distance", gps_distance_m / 1000.0 AS "GPS distance" FROM race', 'suffix:km', 2, '#BFE1C1',
         'Apple-reported distance and independently calculated GPS distance. They can differ because the watch and importer use different methods.'),
        ('N2', 'Time · elapsed & active', 'SELECT elapsed_s AS "Elapsed", active_s AS "Active" FROM race', 'dthms', 0, '#FFC77C',
         'Elapsed includes pauses. Active is the exported workout duration, or a duration derived from explicit pause events. Fractional duration can differ slightly from whole-second start/end timestamps.'),
        ('N3', 'Heart rate · mean & peak', 'SELECT avg_hr_bpm AS "Mean HR", max_hr_bpm AS "Peak HR" FROM race', 'suffix:bpm', 0, '#F299A5',
         'Mean of accepted selected-workout samples and observed maximum; no inferred maximum-heart-rate zones.'),
        ('N4', 'Recorded energy', 'SELECT energy_kcal AS "Workout energy" FROM race', 'suffix:kcal', 0, '#B3A2FF',
         'Energy reported by the workout or its active-energy statistics. Missing calories remain unavailable; nothing is estimated.'),
    ]
    for i, (ref, title, sql, unit, decimals, color, description) in enumerate(stat_specs):
        item = panel(ref, 'stat', title, sql, i*6, 0, 6, 5, unit, decimals, color, description)
        item['options'] = {'reduceOptions': {'values': False, 'calcs': ['lastNotNull'], 'fields': ''},
                           'orientation': 'auto', 'textMode': 'value_and_name', 'colorMode': 'value',
                           'graphMode': 'none', 'justifyMode': 'auto', 'wideLayout': True}

    hr_sql = '''SELECT r.started_at_epoch_s + h.elapsed_s AS time, h.bpm AS "Heart rate"
FROM heart_rate h CROSS JOIN race r
UNION ALL
SELECT r.started_at_epoch_s + h.previous_s + 0.001 AS time, NULL AS "Heart rate"
FROM (SELECT elapsed_s, LAG(elapsed_s) OVER (ORDER BY elapsed_s) AS previous_s FROM heart_rate) h CROSS JOIN race r
WHERE h.elapsed_s - h.previous_s > 60
ORDER BY time'''
    pace_sql = '''SELECT r.started_at_epoch_s + p.elapsed_s AS time, p.pace_s_km / 60.0 AS "Rolling pace"
FROM route_points p CROSS JOIN race r ORDER BY time'''
    elevation_sql = '''SELECT r.started_at_epoch_s + p.elapsed_s AS time, p.elevation_m AS "Elevation"
FROM route_points p CROSS JOIN race r
UNION ALL
SELECT r.started_at_epoch_s + p.previous_s + 0.001 AS time, NULL AS "Elevation"
FROM (SELECT elapsed_s, segment, LAG(elapsed_s) OVER (ORDER BY seq) AS previous_s,
LAG(segment) OVER (ORDER BY seq) AS previous_segment FROM route_points) p CROSS JOIN race r
WHERE p.segment != p.previous_segment
ORDER BY time'''
    for i, (ref, title, sql, unit, color, description) in enumerate([
        ('N5', 'Heart rate · recorded timeline', hr_sql, 'suffix:bpm', '#F299A5', 'Actual sample timestamps. Gaps longer than 60 seconds are disconnected; null means unavailable.'),
        ('N6', 'Pace · rolling GPS', pace_sql, 'suffix:min/km', '#BFE1C1', 'Approximately trailing 30-second pace derived by the importer, shown in decimal minutes per kilometer. Segment starts and unavailable pace remain null.'),
        ('N7', 'Elevation · GPS profile', elevation_sql, 'suffix:m', '#FFC77C', 'Recorded GPS elevations. The trace breaks at route segment changes; altitude noise is not corrected.'),
    ]):
        item = panel(ref, 'timeseries', title, sql, i*8, 5, 8, 9, unit, 1 if ref != 'N6' else 2, color, description, timeseries=True)
        item['fieldConfig']['defaults']['custom'] = {'drawStyle': 'line', 'lineInterpolation': 'linear', 'lineWidth': 2,
            'fillOpacity': 10, 'gradientMode': 'none', 'showPoints': 'never', 'pointSize': 3, 'spanNulls': False,
            'insertNulls': False, 'axisPlacement': 'auto', 'axisColorMode': 'text', 'axisBorderShow': False,
            'scaleDistribution': {'type': 'linear'}, 'hideFrom': {'legend': False, 'tooltip': False, 'viz': False},
            'stacking': {'mode': 'none', 'group': 'A'}, 'thresholdsStyle': {'mode': 'off'}}
        if ref == 'N6':
            item['fieldConfig']['defaults']['custom']['axisWidth'] = 110
        item['options'] = {'tooltip': {'mode': 'multi', 'sort': 'none', 'hideZeros': False},
                           'legend': {'showLegend': False, 'displayMode': 'list', 'placement': 'bottom', 'calcs': []}}

    split_sql = '''SELECT 'Km ' || km || CASE WHEN is_partial = 1 THEN ' *' ELSE '' END AS "Split",
pace_s_km / 60.0 AS "Pace" FROM splits ORDER BY km'''
    item = panel('N8', 'barchart', 'Kilometer split pace', split_sql, 0, 14, 12, 10, 'suffix:min/km', 2, '#BFE1C1',
                 'Elapsed pace for each GPS-derived kilometer; lower is faster. * marks a partial final kilometer, normalized to min/km.')
    item['options'] = {'xField': 'Split', 'orientation': 'vertical', 'xTickLabelRotation': 0, 'xTickLabelSpacing': 0,
                       'showValue': 'auto', 'stacking': 'none', 'groupWidth': 0.7, 'barWidth': 0.85, 'barRadius': 0.1,
                       'fullHighlight': False, 'tooltip': {'mode': 'single', 'sort': 'none'},
                       'legend': {'showLegend': False, 'displayMode': 'list', 'placement': 'bottom', 'calcs': []}}
    item['fieldConfig']['defaults']['min'] = 0
    item['fieldConfig']['defaults']['custom'] = {'lineWidth': 0, 'fillOpacity': 90, 'gradientMode': 'none',
                                                'axisPlacement': 'auto', 'axisColorMode': 'text', 'axisBorderShow': False,
                                                'axisWidth': 110}

    table_sql = '''SELECT km AS "Km", CASE WHEN is_partial = 1 THEN 'Partial' ELSE 'Full km' END AS "Coverage",
distance_m / 1000.0 AS "Distance", elapsed_s AS "Elapsed", pace_s_km / 60.0 AS "Pace",
avg_hr_bpm AS "Mean HR", elevation_gain_m AS "Climb" FROM splits ORDER BY km'''
    item = panel('N9', 'table', 'Kilometer splits · detail', table_sql, 12, 14, 12, 10, description='One row per split. Distance and partial status are explicit; missing HR or elevation is shown as —.')
    item['fieldConfig']['defaults']['custom'] = {'align': 'auto', 'cellOptions': {'type': 'auto'}, 'inspect': False}
    item['fieldConfig']['overrides'] = [
        {'matcher': {'id': 'byName', 'options': name}, 'properties': [{'id': 'unit', 'value': unit}, {'id': 'decimals', 'value': decimals}]}
        for name, unit, decimals in [('Km', 'none', 0), ('Distance', 'suffix:km', 3), ('Elapsed', 'dthms', 0),
                                     ('Pace', 'suffix:min/km', 2), ('Mean HR', 'suffix:bpm', 0), ('Climb', 'suffix:m', 1)]
    ]
    item['options'] = {'showHeader': True, 'cellHeight': 'sm', 'sortBy': [{'displayName': 'Km', 'desc': False}],
                       'footer': {'show': False, 'reducer': ['sum'], 'countRows': False, 'fields': ''}}

    map_sql = '''SELECT r.started_at_epoch_s + p.elapsed_s AS time, p.lat AS "Latitude", p.lon AS "Longitude",
p.elevation_m AS "Elevation", p.distance_m / 1000.0 AS "Distance", p.segment AS "Segment"
FROM route_points p CROSS JOIN race r ORDER BY p.seq'''
    item = panel('N10', 'geomap', 'Recorded course · native Geomap', map_sql, 0, 24, 24, 16,
                 description='Recorded GPS coordinates over OpenStreetMap. The installer creates one route layer per connected segment so gaps are never bridged. A directly imported export safely shows point markers. Basemap tiles require internet access.')
    item['targets'][0]['timeColumns'] = ['time']
    # Grafana 12.1 defaults view.zoom to 1 and uses zoom as the fit cap; set it explicitly.
    item['options'] = {'view': {'id': 'fit', 'allLayers': True, 'padding': 15, 'zoom': 18, 'maxZoom': 18},
        'basemap': {'type': 'osm-standard', 'name': 'OpenStreetMap', 'config': {}},
        'controls': {'showZoom': True, 'mouseWheelZoom': True, 'showAttribution': True, 'showScale': True, 'scaleUnits': 'metric', 'showMeasure': True},
        'tooltip': {'mode': 'details'},
        'layers': [{'type': 'markers', 'name': 'Recorded GPS points', 'filterData': {'id': 'byRefId', 'options': 'N10'},
                    'location': {'mode': 'coords', 'latitude': 'Latitude', 'longitude': 'Longitude'},
                    'config': {'showLegend': False, 'style': {'color': {'fixed': '#A35220'}, 'size': {'fixed': 3, 'min': 3, 'max': 3},
                               'opacity': 0.85, 'symbol': {'mode': 'fixed', 'fixed': 'img/icons/marker/circle.svg'}}}, 'tooltip': True}]}
    return panels


def award_asset(name):
    """Embed only the small checked-in public-domain context assets."""
    return 'data:image/jpeg;base64,' + base64.b64encode((ROOT / 'assets/award' / name).read_bytes()).decode()


def topomaps():
    result = []
    for locality in ('vail','frederick'):
        metadata = json.loads((ROOT / 'assets/award' / ('usgs-'+locality+'.json')).read_text())
        result.append({'locality': locality.title(), 'bounds': metadata['bounds'], 'image': award_asset('usgs-'+locality+'.jpg')})
    return result


def companion_query():
    return """SELECT p.elapsed_s,
    CASE WHEN p.pace_s_km IS NULL OR p.elapsed_s BETWEEN 3220 AND 3400 THEN NULL
         ELSE ROUND(p.pace_s_km/60.0 * (1 + ((p.seq % 9)-4)/100.0),2) END AS fictional_pace_min_km,
    CASE WHEN p.elapsed_s BETWEEN 3220 AND 3400 THEN NULL
         ELSE ROUND(60 + (10 - ABS((p.seq % 40)-20)/2.0) + p.elapsed_s * 9/r.elapsed_s,1) END AS fictional_hr_bpm,
    CASE WHEN p.elapsed_s BETWEEN 3220 AND 3400 THEN NULL
         ELSE ROUND(88 - 22 * p.elapsed_s/r.elapsed_s + (p.seq % 11)/10.0,1) END AS fictional_hydration_index
    FROM route_points p CROSS JOIN race r WHERE r.synthetic=1 ORDER BY p.seq"""

def public_run_intro(root):
    evidence = json.loads((ROOT / 'assets/award/public-workout-summary.json').read_text())
    elapsed = int(evidence['elapsed_s'])
    pace = round(elapsed / float(evidence['distance_km']))
    values = {'__REAL_DISTANCE__': f"{evidence['distance_km']:.2f} km", '__REAL_ELAPSED__': f'{elapsed//3600}:{elapsed//60%60:02d}:{elapsed%60:02d}', '__REAL_PACE__': f'{pace//60}:{pace%60:02d}', '__REAL_GPS__': f"{evidence['gps_observations']:,}", '__REAL_HR__': f"{evidence['runner_hr_observations']:,}", '__REAL_SOURCE__': evidence['source_url']}
    markup = (root / 'field-note.html').read_text()
    for k, v in values.items(): markup = markup.replace(k, v)
    return markup


def editorial_panels():
    """Purposeful community plugins, separate from the existing native panels."""
    root = ROOT / 'panels/award'
    text_sql = """SELECT CASE WHEN synthetic=1 THEN 'FICTIONAL PREVIEW' ELSE 'RECORDED LOCALLY' END AS data_origin,
    point_count AS route_samples, (SELECT COUNT(*) FROM splits) AS split_count FROM race"""
    chart_sql = "SELECT km, elevation_gain_m, pace_s_km, avg_hr_bpm, is_partial, distance_m FROM splits ORDER BY km"
    # Deterministic illustrative values are generated only for fictional workouts; there are no animal-sensor readings.
    companion_sql = companion_query()
    care_sql = "SELECT CASE WHEN synthetic=1 THEN 'FICTIONAL REHEARSAL CONTEXT · NOT A CARE RECORD' ELSE 'RECORDED RUN · NO BURRO SENSOR OR CARE RECORD COLLECTED' END AS care_mode FROM race"
    evidence=json.loads((ROOT/'community-rehearsal/evidence/evaluation.json').read_text())
    care_html=(root/'care-note.html').read_text().replace('__BEFORE__',str(evidence['before']['false_closures'])).replace('__AFTER__',str(evidence['after']['false_closures'])).replace('__CASES__',str(evidence['before']['cases']))
    note = {'id': 201, 'type': 'marcusolsson-dynamictext-panel', 'pluginVersion': AWARD_PLUGIN_VERSIONS['marcusolsson-dynamictext-panel'],
        'title': 'Meet the team · introduction', 'transparent': True, 'gridPos': {'x':0,'y':0,'w':24,'h':10},
        'datasource': dict(SOURCE), 'targets': [query('G1', text_sql)], 'fieldConfig': {'defaults':{},'overrides':[]},
        'options': {'content': public_run_intro(root), 'styles': (root/'field-note.css').read_text().replace('__ARCHIVE_PHOTO__',award_asset('colorado-front-range-1873.jpg'))+'\n'+(root/'stat-cards.css').read_text(),
            'renderMode':'everyRow', 'editor':{'format':'none','language':'html'}, 'editors':[],
            'afterRender':'','helpers':'','externalScripts':[],'externalStyles':[],'contentPartials':[],
            'defaultContent':'No workout has been loaded.','wrap':True}}
    chart = {'id': 202, 'type':'volkovlabs-echarts-panel','pluginVersion':AWARD_PLUGIN_VERSIONS['volkovlabs-echarts-panel'],
        'title':'Field journal · split fingerprint','transparent':True,'gridPos':{'x':0,'y':37,'w':24,'h':9},
        'datasource':dict(SOURCE),'targets':[query('G2',chart_sql)],'fieldConfig':{'defaults':{},'overrides':[]},
        'options':{'getOption':(root/'split-fingerprint.js').read_text(),'renderer':'svg','editorMode':'code',
            'editor':{'format':'none'},'themeEditor':{'name':'default','config':'{}'},'map':'none',
            'visualEditor':{'dataset':[],'series':[],'code':''},'baidu':{'key':'','callback':'bmapReady'},
            'gaode':{'key':'','plugin':'AMap.Scale,AMap.ToolBar'},'google':{'key':'','callback':'gmapReady'}}}
    companion = {**chart, 'id':203,'title':'Field journal · fictional companion signals','gridPos':{'x':12,'y':46,'w':12,'h':15},
        'targets':[query('G3',companion_sql)],'options':{**chart['options'],'getOption':(root/'companion.js').read_text()}}
    care = {**note,'id':204,'title':'Care notebook · before, during, after','gridPos':{'x':0,'y':46,'w':12,'h':15},
        'targets':[query('G4',care_sql)],'options':{**note['options'],'content':care_html,'styles':(root/'care-note.css').read_text()}}
    return note, chart, care, companion


def build(edition="original"):
    panel = ROOT / 'panels/race'
    dashboard = json.loads((panel / 'dashboard.template.json').read_text())
    options = dashboard['panels'][0]['options']
    options['html'] = (panel / 'panel.html').read_text().replace('__SPRITE_DATA__', '')
    options['css'] = (panel / 'panel.css').read_text()
    options['onInit'] = (panel / 'on-init.js').read_text()
    options['codeData'] = json.dumps({'tileUrl': 'https://tile.openstreetmap.org/{z}/{x}/{y}.png', 'sprite': 'data:image/png;base64,' + base64.b64encode((ROOT / 'assets/runner-and-miles.png').read_bytes()).decode()})
    dashboard['panels'] = native_panels() + dashboard['panels']
    if edition == 'award':
        extras = ROOT / 'panels/award'
        replay = dashboard['panels'][-1]
        dashboard.update(uid=AWARD_UID, title='Siva & Miles | Four Hooves, Two Feet', description='Golden Grot edition: a replay-first personal race journal with cursor-aligned insight and explicit signal quality.')
        dashboard['tags'].append('golden-grot')
        dashboard['style'] = 'dark'
        dashboard['links'] = [{
            'title': 'Explore project on GitHub', 'type': 'link',
            'url': 'https://github.com/sivalinb/burro-race-replay',
            'icon': 'external link', 'tooltip': 'Source code, reproducible demo and project story',
            'targetBlank': True, 'includeVars': False, 'keepTime': False, 'asDropdown': False, 'tags': []
        }]
        replay['title'] = 'Course replay · map and playback'
        replay['gridPos'].update(x=0,y=16,w=15,h=21)
        replay['targets'].append(query('G5',companion_query()))
        options = replay['options']
        fragments = ['debrief.html', 'insights.html', 'companion-cursor.html', 'quality.html']
        hidden = '<div class="award-controller" hidden>' + ''.join((extras / frag).read_text() for frag in fragments) + '</div>'
        options['html'] = options['html'].replace('class="br waiting"', 'class="br waiting award"').replace('FOLLOW THE FOOTSTEPS', 'FOUR HOOVES · TWO FEET · ONE JOURNEY').replace('</section>\n  <footer', '</section>' + hidden + '\n  <footer')
        options['css'] += '\n' + (extras / 'insights.css').read_text().replace('__COLORADO_PHOTO__',award_asset('colorado-arapaho-refuge-2019.jpg'))
        options['html'] = options['html'].replace('</section><div class="award-controller"', '<div class="trail-note"><div><span>THE TEAM RULE</span><strong>Finish as one.</strong><small>One runner, one burro (donkey), no riding.</small></div><div><span>CARE BEFORE PACE</span><strong>Observe the teammate.</strong><small>Handler and veterinary judgment stay with people. <a href="https://www.packburroracing.org/programs/rules" target="_blank" rel="noopener">WPBA recommendations</a>.</small></div></div></section><div class="award-controller"',1)
        options['html'] = options['html'].replace('</span></header>', '</span><span class="photo-credit">Arapaho National Wildlife Refuge, CO · Tom Koerner / USFWS · context photo</span></header>',1)
        properties=json.loads(options['codeData'])
        properties['topomaps']=topomaps()
        properties['replayChannel']='burro-grot:award-v1'
        options['codeData']=json.dumps(properties)
        options['onInit'] = (extras / 'insights.js').read_text() + '\n' + options['onInit']
        for p in dashboard['panels'][:-1]:
            p['gridPos']['y'] += 61
            # Match the replay stat cards by metric family; retain the native visualizations,
            # native field units, thresholds, tooltips and all query behavior.
            palette = {101:'#8bd9cc',102:'#ffca92',103:'#f0a3b8',104:'#c5b9ee',
                       105:'#f0a3b8',106:'#a6cbff',107:'#c1d69d',108:'#a6cbff'}
            color = p.get('fieldConfig',{}).get('defaults',{}).get('color',{})
            if p['id'] in palette:
                color['fixedColor'] = palette[p['id']]
            if p['type'] == 'stat':
                icons = {101:'↔',102:'◷',103:'♥',104:'◇'}
                p['title'] = icons[p['id']] + '  ' + p['title']
                p['options'].update(orientation='auto', wideLayout=False, justifyMode='center',
                                    text={'titleSize':13,'valueSize':30})
            elif p['type'] == 'timeseries':
                p['fieldConfig']['defaults']['custom'].update(fillOpacity=14,gradientMode='opacity')
            elif p['type'] == 'table':
                color_by_name = {'Distance':palette[101], 'Elapsed':palette[102],
                                 'Pace':palette[106], 'Mean HR':palette[103], 'Climb':palette[107]}
                width_by_name = {'Km':45,'Coverage':95,'Distance':101,'Elapsed':99,'Pace':101,'Mean HR':95,'Climb':88}
                for override in p['fieldConfig']['overrides']:
                    name = override['matcher']['options']
                    override['properties'].append({'id':'custom.width','value':width_by_name[name]})
                    color = color_by_name.get(name)
                    if color:
                        override['properties'].extend([
                            {'id':'color','value':{'mode':'fixed','fixedColor':color}},
                            {'id':'custom.cellOptions','value':{'type':'color-text'}}
                        ])
        note, chart, care, companion = editorial_panels()
        sync_panels = []
        for pid, ref, title, frag, grid in [
                (205,'G6','Race moments · interactive timeline','debrief.html',{'x':0,'y':10,'w':24,'h':6}),
                (206,'G7','At the replay cursor · runner signals','insights.html',{'x':15,'y':16,'w':9,'h':8}),
                (207,'G8','Companion at cursor · imaginary signals','companion-cursor.html',{'x':15,'y':24,'w':9,'h':6}),
                (208,'G9','Signal quality · connected track time','quality.html',{'x':15,'y':30,'w':9,'h':7})]:
            part = deepcopy(replay)
            part.update(id=pid,title=title,gridPos=grid,targets=[query(ref,'SELECT synthetic FROM race')])
            part['options'].update(html=(extras/frag).read_text(),css=(extras/'panel-cards.css').read_text()+'\n'+(extras/'stat-cards.css').read_text(),onInit=(extras/'panel-sync.js').read_text(),onRender='if (htmlNode.__awardSyncRequest) htmlNode.__awardSyncRequest();',codeData=json.dumps({'replayChannel':'burro-grot:award-v1'}))
            sync_panels.append(part)
        dashboard['panels'] = [note, replay, *sync_panels, chart, care, companion] + dashboard['panels'][:-1]
        for p in dashboard['panels']:
            p['datasource']['uid'] = AWARD_SOURCE_UID
            for t in p['targets']:
                t['datasource']['uid'] = AWARD_SOURCE_UID
    dashboard['graphTooltip'] = 1
    dashboard['timepicker']['hidden'] = False
    return json.dumps(dashboard, ensure_ascii=False, indent=2) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--edition', choices=['original', 'award'], default='original')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    out = ROOT / 'dashboards' / ((AWARD_UID if args.edition == 'award' else 'burro-race-replay') + '.json')
    expected = build(args.edition)
    if args.check:
        if not out.exists() or out.read_text() != expected:
            raise SystemExit('Dashboard export is outdated. Run python3 scripts/build_dashboard.py')
    else:
        out.parent.mkdir(exist_ok=True)
        out.write_text(expected)
    print(('Verified ' if args.check else 'Built ') + str(out.relative_to(ROOT)))


if __name__ == '__main__':
    main()
