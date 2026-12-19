"""Offline checks. Run with python -m unittest discover -s tests."""
import json
from pathlib import Path
import sys
import unittest
import re

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'studio'))
import credits
from edit import CHAPTERS,read_script
from picture import SEPARATE,EXPERT

class ProjectTests(unittest.TestCase):
    def test_credits(self):
        self.assertEqual(credits.build(),(ROOT/'CREDITS.md').read_text(encoding='utf-8'))
        assets=credits.load('archive')
        for filename,item in assets.items():
            self.assertTrue(filename.startswith('archive/') or filename=='general.sf2')
            self.assertNotIn('..',filename)
            self.assertRegex(item['sha256'],r'^[a-f0-9]{64}$')
            for k in ['page','author','license','license_url']:self.assertTrue(item[k])
            self.assertNotIn('bilibili.com',item['url'])
    def test_review_sources(self):
        cues=read_script(); ids=[q['id'] for q in cues]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertTrue(set(EXPERT)<=SEPARATE)
        index={e['cue']:e for q in credits.load('watch') for e in q['clips']}
        for q in cues:
            if 'insert' in q:
                key=q['id'];a=index[key]
                self.assertIn(key,SEPARATE)
                self.assertAlmostEqual(q['insert']['start'],a['start'],places=2)
                self.assertAlmostEqual(q['insert']['seconds'],a['end']-a['start'],places=2)
        chapters=json.loads((ROOT/'film/chapters.json').read_text(encoding='utf8'))
        self.assertEqual([(e['key'],e['title']) for e in chapters],CHAPTERS)
        self.assertEqual([ids.index(k) for k,t in CHAPTERS],sorted(ids.index(k) for k,t in CHAPTERS))
    def test_open_subtitles(self):
        s=(ROOT/'captions/ManU5-open.srt').read_text(encoding='utf8')
        self.assertNotIn('王楚淇　',s)
        self.assertNotIn('粤语解说　',s)
        pairs=re.findall(r'(\d\d:\d\d:\d\d,\d\d\d) --> (\d\d:\d\d:\d\d,\d\d\d)',s)
        self.assertGreater(len(pairs),200)
        last='00:00:00,000'
        for a,b in pairs:
            self.assertLessEqual(last,a)
            self.assertLess(a,b)
            last=b
        self.assertEqual('WEBVTT\n\n'+s.replace(',','.'),(ROOT/'docs/ManU5-open.vtt').read_text(encoding='utf8'))
if __name__=='__main__':unittest.main()
