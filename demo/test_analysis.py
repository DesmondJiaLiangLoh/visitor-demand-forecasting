import unittest, json
from pathlib import Path
class TestResults(unittest.TestCase):
    def setUp(self): self.r=json.loads((Path(__file__).resolve().parents[1]/'results.json').read_text())
    def test_horizons(self):
        self.assertEqual(len(self.r['forecast']),28)
        self.assertLess(max(self.r['validation_origins']),min(self.r['test_origins']))
        for i,row in enumerate(self.r['forecast'],1):
            rule=next(x for x in self.r['routing'] if x['start']<=i<=x['end'])
            self.assertEqual(row['routed'],row[rule['model']])
    def test_metrics(self):
        self.assertTrue(all(v['mae']>=0 for v in self.r['metrics'].values()))
