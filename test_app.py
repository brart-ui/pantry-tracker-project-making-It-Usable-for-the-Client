"""Automated CSV and console checks: python -m unittest -v test_app.py."""
import contextlib
import csv
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import app

ROOT = Path(__file__).resolve().parent


def console(typed):
    return subprocess.run([sys.executable, str(ROOT / 'app.py')], input=typed,
                          text=True, capture_output=True, timeout=5)


class PantryTests(unittest.TestCase):
    def test_inventory(self):
        items = app.load_data(app.DATA_FILE)
        self.assertEqual(len(items), 32)
        self.assertEqual(len({p['item'].lower() for p in items}), 32)
        self.assertTrue(all(type(p['quantity']) is int and type(p['low_stock_level']) is int for p in items))
        self.assertEqual(len(app.get_low_stock(items)), 11)

    def test_missing_csv(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(app.load_data(ROOT / 'missing-pantry-file.csv'), [])
        self.assertIn('Could not load pantry data', out.getvalue())

    def test_damaged_csv(self):
        header = ','.join(app.FIELDS) + '\n'
        for contents in ('item,category\na,b\n', header + 'a,b,thirty,1,2028-01-01,cans\n',
                         header + 'a,b,2,1,wrong,cans\n', header + 'a,b,2,1,2028-01-01,cans,extra\n'):
            with self.subTest(contents=contents), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / 'bad.csv'
                path.write_text(contents)
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(app.load_data(path), [])

    def test_csv_edit(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'edited.csv'
            with path.open('w', newline='') as file:
                writer = csv.DictWriter(file, fieldnames=app.FIELDS)
                writer.writeheader()
                writer.writerow(dict(item='Canned Corn', category='Vegetables', quantity=35,
                                     low_stock_level=4, best_by_date='2028-06-30', unit='cans'))
            self.assertEqual(app.load_data(path)[0]['quantity'], 35)

    def test_console_cases(self):
        cases = [
            ('1\nCanned Corn\n4\n', 'On hand: 12 cans'),
            ('1\n  CANNED    CORN  \n4\n', 'On hand: 12 cans'),
            ('2\nhow many cans of corn do we have?\n4\n', 'On hand: 12 cans'),
            ('2\nHOW MUCH PEANUT BUTTER DO WE HAVE?\n4\n', 'On hand: 5 jars'),
            ('2\nhow many beans do we have?\n4\n', 'Multiple items match.'),
            ('2\nwhat is low?\n4\n', 'Canned Spinach\n  On hand: 0 cans'),
            ('2\nhow many rice do we have?\n4\n', 'Brown Rice\n  On hand: 2 bags'),
            ('1\ncornmeal\n4\n', 'No matching item found.'),
            ('2\nhow many dragon fruit do we have?\n4\n', 'Try: how many cans of corn do we have?'),
            ('2\nwhat is the weather?\n4\n', 'I can answer how much of an item'),
            ('1\n\n4\n', 'No matching item found.'),
            ('9\n4\n', 'Please choose 1, 2, 3, or 4.'),
            ('abc\n4\n', 'Please choose 1, 2, 3, or 4.'),
            ('3\nCanned Corn\n2\n3\n4\n', 'need 6 cans for 3 days; 12 on hand; buy 0 cans.'),
            ('3\nCanned Corn\n3\n4\n4\n', 'need 12 cans for 4 days; 12 on hand; buy 0 cans.'),
            ('3\nCanned Corn\n5\n3\n4\n', 'need 15 cans for 3 days; 12 on hand; buy 3 cans.'),
            ('3\nCanned Corn\nthirty\n-5\n0\n2\n1\n4\n', 'Please enter a whole number greater than 0'),
            ('3\nRice\n9\n2\n1\n1\n4\n', 'Several items match:'),
            ('3\nCanned Corn\n2\nnope\n-3\n3\n4\n', 'need 6 cans for 3 days; 12 on hand; buy 0 cans.'),
            ('2\nhow many pea do we have?\n4\n', 'Multiple items match.'),
            ('3\nDragon Fruit\n4\n', 'No matching item found.'),
            ('4\n', 'Goodbye!'),
        ]
        for typed, expected in cases:
            with self.subTest(typed=typed):
                result = console(typed)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(expected, result.stdout)
                self.assertTrue(result.stdout.endswith('Goodbye!\n'))
        invalid = console('3\nCanned Corn\nthirty\n-5\n0\n2\n1\n4\n')
        self.assertEqual(invalid.stdout.count('Please enter a whole number greater than 0'), 3)

    def test_closed_input_in_submenu(self):
        result = console('3\nCanned Corn\n')
        self.assertEqual(result.returncode, 0)
        self.assertIn('Goodbye!', result.stdout)


if __name__ == '__main__':
    unittest.main()
