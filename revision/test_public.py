"""Checks that run in a public checkout without research data or models."""
from pathlib import Path
import csv
import hashlib
import json
import tempfile
import unittest
from revision.tables import render

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'docs/aggregates'
REV=BASE/'revision'

def rows(name,**keys):
    with (REV/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return [r for r in csv.DictReader(f) if all(r[k]==v for k,v in keys.items())]

def obj(name):
    return json.loads((REV/(name+'.json')).read_text(encoding='utf8'))

class PublishedResults(unittest.TestCase):
    def test_plan_and_selection(self):
        digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
        frozen=obj('public_selection')
        self.assertEqual(frozen['plan_sha256'],digest(REV/'public_plan.json'))
        self.assertEqual(frozen['script_sha256'],digest(ROOT/'revision/public_panel.py'))
        self.assertEqual(frozen['panel_sha256'],obj('public_scoring')['panel_sha256'])
        self.assertEqual(frozen['total'],2400+12*frozen['challenge_quota'])
        for key,h in obj('public_scoring')['code'].items():
            self.assertEqual(digest(ROOT/key.replace('\\','/')),h)
    def test_scores(self):
        for panel,n,hits in [('main_all',2400,73),('challenge_all',720,360)]:
            scores={r['arm']:float(r['macro']) for r in rows('public_scores',panel=panel,n=str(n),hits=str(hits))}
            self.assertEqual(set(scores),{'A','B','C','D','guard'})
            for r in rows('public_contrasts',panel=panel):
                a,b=r['contrast'].split('-')
                self.assertAlmostEqual(scores[a]-scores[b],float(r['delta']),12)
        # The paired contrast of the two effects has its own bootstrap interval.
        for panel,n,points in [
            ('challenge_miss',360,[-0.85,-1.78,-0.17]),
            ('challenge_hit',360,[-0.27,-1.49,0.96]),
            ('challenge_hit_minus_miss',720,[0.58,-0.87,2.10]),
        ]:
            effect,=rows('public_contrasts',panel=panel,contrast='D-A',n=str(n))
            self.assertEqual([round(100*float(effect[k]),2) for k in ('delta','low','high')],points)
    def test_matched(self):
        r,=rows('joint_pairs',model='berturk',contrast='C-B')
        self.assertEqual((int(r['gained']),int(r['lost'])),(94,99))
        self.assertAlmostEqual(float(r['delta']),-5/(1447*3),12)
        self.assertEqual([round(float(r[k])*100,2) for k in ('low','high')],[-.84,.58])
        for r in rows('matched_operations',subset='all'):
            self.assertEqual((r['n'],r['groups']),('1447','818'))
            self.assertAlmostEqual(float(r['C'])-float(r['B']),float(r['delta']),12)
    def test_reader_aggregates(self):
        for r in rows('reader_classes'):
            self.assertEqual(int(r['n']),sum(int(r[k]) for k in ('positive','neutral','negative')))
            self.assertAlmostEqual(float(r['macro']),sum(float(r[k]) for k in ('neg_f1','neu_f1','pos_f1'))/3,12)
        self.assertEqual([int(r['neutral']) for r in rows('reader_classes',arm='C')],[29,7,42,18,13])
        hist=obj('evidence')['folding']
        self.assertEqual(sum(hist['histogram'].values()),291)
        self.assertEqual(sum(int(k)*n for k,n in hist['histogram'].items()),hist['restored'])
    def test_generate(self):
        with tempfile.TemporaryDirectory() as d:
            render(BASE/'phase5',REV,Path(d))
            self.assertEqual(len(list(Path(d).glob('rows-*.tex'))),18)
            def operations(suffix):
                text=(Path(d)/f'rows-operations{suffix}.tex').read_text(encoding='utf8')
                return [line.removesuffix(r' \\').split(' & ') for line in text.splitlines()]
            full,short=operations(''),operations('-short')
            self.assertEqual([r[0] for r in short],['Folding','Deletion','Insertion','Repetition'])
            self.assertEqual([r[3] for r in short],['1,396','1,297','1,427','1,434'])
            self.assertEqual(short,[[r[0],r[3]+r'\,'+r[4],r[6]+r'\,'+r[7],r[5]] for r in full])
