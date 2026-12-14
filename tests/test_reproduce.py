import csv
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from reproduce import analyze_frame, gini, main


class ReproductionTests(unittest.TestCase):
    def test_gini_known_values(self):
        self.assertAlmostEqual(gini([1, 1, 1]), 0)
        self.assertAlmostEqual(gini([0, 0, 3]), 2 / 3)
        self.assertAlmostEqual(gini([1, 3]), 0.25)
        self.assertAlmostEqual(gini([5]), 0)
        for invalid in ([], [0], [-1, 2], [float('nan')]):
            with self.assertRaises(ValueError):
                gini(invalid)

    def test_workbook_and_cli(self):
        columns = ['guard_fingerprint', 'count', 'guard_weight',
                   'middle_fingerprint', 'count', 'middle_weight',
                   'exit_fingerprint', 'count', 'exit_weight']
        values = [['a', 1, 10, 'c', 3, 10, 'e', 2, 2],
                  ['b', 3, 20, 'd', 1, 20, 'f', 2, 1],
                  [None, None, None, None, None, None, 'g', 0, 3]]
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'fixture.xlsx'
            target = Path(directory) / 'metrics.csv'
            pd.DataFrame(values, columns=columns).to_excel(source, index=False)
            self.assertEqual(main([str(source), '--output', str(target)]), 0)
            with target.open(newline='') as stream:
                rows = list(csv.DictReader(stream))
        self.assertEqual([r['role'] for r in rows], ['guard', 'middle', 'exit'])
        self.assertEqual([int(r['observed_rows']) for r in rows], [2, 2, 2])
        self.assertEqual([int(r['excluded_rows']) for r in rows], [1, 1, 1])
        self.assertAlmostEqual(float(rows[0]['gini']), 0.25)
        self.assertAlmostEqual(float(rows[0]['top_weight_1pct_share']), 0.75)
        self.assertAlmostEqual(float(rows[2]['gini']), 0)

    def test_missing_columns(self):
        with self.assertRaisesRegex(ValueError, 'missing guard columns'):
            analyze_frame(pd.DataFrame({'count': [1]}), 'fixture')


if __name__ == '__main__':
    unittest.main()
