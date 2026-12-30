"""Award edition contract tests; use only generated fictional SQLite fixtures."""
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import build_dashboard as builder
import install_grafana as installer
from import_workout import write_database
from make_demo import demo_data
from make_award_preview import make_preview


class AwardTests(unittest.TestCase):
    def test_separate_dashboard_and_source(self):
        original = json.loads(builder.build())
        award = json.loads(builder.build('award'))
        self.assertEqual(original['uid'], 'burro-race-replay')
        self.assertEqual(award['uid'], builder.AWARD_UID)
        self.assertEqual(original['panels'][-1]['id'], award['panels'][1]['id'])
        panels = {p['id']:p for p in award['panels']}
        self.assertEqual(panels[205]['gridPos']['y'], award['panels'][0]['gridPos']['h'])
        self.assertEqual(panels[1]['gridPos']['y'], panels[205]['gridPos']['y'] + panels[205]['gridPos']['h'])
        self.assertIn('Miles is my burro (donkey)', award['panels'][0]['options']['content'])
        self.assertIn('The finish line belongs to both of us', award['panels'][0]['options']['content'])
        intro = award['panels'][0]['options']['content']
        self.assertIn('MY RECORDED OUTING · PUBLIC SUMMARY', intro)
        self.assertIn('9.77 km', intro)
        self.assertIn('1:40:18', intro)
        self.assertIn('10:16', intro)
        self.assertIn('DISPLAYED REPLAY: {{data_origin}}', intro)
        self.assertNotIn('__REAL_', intro)
        self.assertEqual(intro.count('class="trail-stat '),3)
        self.assertEqual(panels[206]['options']['html'].count('class="trail-stat '),4)
        self.assertEqual(panels[207]['options']['html'].count('class="trail-stat '),3)
        for kind in ['distance','time','pace','heart','elevation','water','quality']:
            self.assertIn('.stat-'+kind+'{--ink:', panels[206]['options']['css'])
        source = (Path(__file__).resolve().parents[1] / 'community-rehearsal/docs/PROJECT_OVERVIEW.md').read_text()
        self.assertIn('9.77 km in 1h 40m 18s', source)
        html = award['panels'][1]['options']['html']
        self.assertIn('class="award-controller" hidden', html)
        self.assertIn('event-track', panels[205]['options']['html'])
        self.assertIn('award-distance', panels[206]['options']['html'])
        self.assertIn('award-burro-hr', panels[207]['options']['html'])
        self.assertIn('award-quality-track', panels[208]['options']['html'])
        self.assertTrue(all('replayChannel' in panels[i]['options']['codeData'] for i in [1,205,206,207,208]))
        self.assertEqual(html.count('id="award-slow"'), 1)
        self.assertGreater(html.index('class="trail-note"'), html.index('id="play"'))
        self.assertLess(html.index('class="trail-note"'), html.index('class="award-controller"'))
        self.assertIn('Learn about the sport', award['panels'][0]['options']['content'])
        self.assertIn('https://github.com/sivalinb/burro-race-replay', award['panels'][0]['options']['content'])
        self.assertEqual(award['links'][0]['url'], 'https://github.com/sivalinb/burro-race-replay')
        self.assertNotIn('https://github.com/sivalinb/burro-race-replay', str(original.get('links', [])))
        self.assertIn("backgroundColor:'transparent'", panels[202]['options']['getOption'])
        self.assertIn("backgroundColor:'transparent'", panels[203]['options']['getOption'])
        care, companion = panels[204],panels[203]
        self.assertEqual(care['gridPos']['h'], companion['gridPos']['h'])
        self.assertEqual(care['gridPos']['y'], companion['gridPos']['y'])
        self.assertEqual(care['gridPos']['w'] + companion['gridPos']['w'], 24)
        self.assertIn('height:100%', care['options']['styles'])
        for i, first in enumerate(award['panels']):
            a = first['gridPos']
            for second in award['panels'][i+1:]:
                b = second['gridPos']
                self.assertFalse(a['x'] < b['x'] + b['w'] and b['x'] < a['x'] + a['w'] and a['y'] < b['y'] + b['h'] and b['y'] < a['y'] + a['h'], (first['title'], second['title']))
        self.assertEqual(award['panels'][0]['type'],'marcusolsson-dynamictext-panel')
        self.assertEqual(panels[202]['type'],'volkovlabs-echarts-panel')
        self.assertTrue(all(p['gridPos']['y'] >=57 for p in award['panels'] if 101<=p['id']<=110))
        self.assertEqual(len(award['panels']), 19)
        expected = {101:'#8bd9cc',102:'#ffca92',103:'#f0a3b8',104:'#c5b9ee',
                    105:'#f0a3b8',106:'#a6cbff',107:'#c1d69d',108:'#a6cbff'}
        for pid, ink in expected.items():
            self.assertEqual(panels[pid]['fieldConfig']['defaults']['color']['fixedColor'],ink)
        for pid in range(101,105):
            self.assertEqual(panels[pid]['type'],'stat')
            self.assertEqual(panels[pid]['options']['text']['valueSize'],30)
        self.assertEqual(panels[105]['fieldConfig']['defaults']['custom']['spanNulls'],False)
        self.assertEqual(len(installer.dashboard_targets(award,source_uid=builder.AWARD_SOURCE_UID)),23)
        with self.assertRaises(RuntimeError):
            installer.dashboard_targets(award)
        self.assertNotIn('award-distance',original['panels'][-1]['options']['html'])
        self.assertIn('award-distance',award['panels'][1]['options']['html'])

    def test_both_fictional_workouts_execute_every_query(self):
        award=json.loads(builder.build('award'))
        for name in ('classic','award-gap'):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                db=Path(tmp)/'fixture.sqlite'
                write_database(db,demo_data(name))
                with sqlite3.connect(db) as conn:
                    self.assertEqual(conn.execute('select synthetic from race').fetchall(),[(1,)])
                    for t in installer.dashboard_targets(award,source_uid=builder.AWARD_SOURCE_UID):
                        conn.execute(t['queryText']).fetchall()
                    segments=conn.execute('select count(distinct segment) from route_points').fetchone()[0]
                    self.assertEqual(segments,2 if name=='classic' else 3)
                    sim=next(t for t in installer.dashboard_targets(award,source_uid=builder.AWARD_SOURCE_UID) if t['refId']=='G3')
                    rows=conn.execute(sim['queryText']).fetchall()
                    self.assertTrue(rows);self.assertTrue(any(row[1] is None and row[2] is None and row[3] is None for row in rows))
                    conn.execute('UPDATE race SET synthetic=0')
                    self.assertEqual(conn.execute(sim['queryText']).fetchall(),[])
                    conn.execute('UPDATE race SET synthetic=1')
                    gaps=conn.execute('select max(dt) from (select elapsed_s-lag(elapsed_s) over(order by elapsed_s) dt from heart_rate)').fetchone()[0]
                    self.assertEqual(gaps,16 if name=='classic' else 96)

    def test_offline_preview_has_only_fictional_data_and_no_external_loader(self):
        html=make_preview()
        self.assertIn('Offline preview of the actual Grafana replay panel',html)
        self.assertIn('not a running Grafana server',html)
        self.assertIn('award-gap',html)
        self.assertIn('classic',html)
        self.assertNotIn('<script src=',html)
        self.assertEqual(html.count('</script>'),1)


if __name__=='__main__': unittest.main()
