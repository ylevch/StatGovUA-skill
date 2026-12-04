"""Offline checks for observed Ukrstat JSON quirks and metadata inheritance."""
import importlib.util
import json
from pathlib import Path
import unittest
from argparse import Namespace

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / 'tests/fixtures'
spec = importlib.util.spec_from_file_location('ukrstat', ROOT / 'ukrstat/scripts/ukrstat.py')
ukrstat = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ukrstat)


class DecodeTests(unittest.TestCase):
    def test_recorded_null_flag_unsorted_time_and_attributes(self):
        raw = json.loads((FIXTURES / 'price-sample.json').read_text(encoding='utf-8'))
        rows = ukrstat.decode(raw)
        self.assertEqual(len(rows), 14)
        null = next(r for r in rows if r['OBS_VALUE'] is None)
        self.assertEqual(null['OBS_FLAG'], '0')
        self.assertEqual(null['TIME_PERIOD'], '2020')
        self.assertIn('en', null['NOTES_DS'])
        self.assertEqual(rows[0]['UNITS_OF_MEASURE'], '1090')
        self.assertEqual(rows[0]['SCALE'], '0')
        self.assertEqual(rows[0]['TIME_PERIOD'], '2024')

    def test_real_download_labels_and_bounds(self):
        for name, count in [('wheat-prices', 5), ('wheat-harvests', 5), ('france-services', 10)]:
            rows = ukrstat.decode(json.loads((FIXTURES / (name + '.json')).read_text(encoding='utf-8')))
            metadata = json.loads((FIXTURES / (name + '-structure.json')).read_text(encoding='utf-8'))
            rows = ukrstat.enrich(rows, ukrstat.components(metadata, metadata['dataStructures'][0]))
            self.assertEqual(len(rows), count)
            self.assertEqual({r['TIME_PERIOD'] for r in rows}, {'2020', '2021', '2022', '2023', '2024'})
            self.assertTrue(all(r['UNITS_OF_MEASURE_LABEL_EN'] for r in rows))
            self.assertTrue(all(r['INDICATOR_LABEL_UK'] for r in rows))

    def test_flat_multi_measure_multiple_structure_indices(self):
        structure = {'dimensions': {'observation': [{'id': 'TIME_PERIOD', 'values': [{'value': '2024-Q1'}]}]},
                     'measures': {'observation': [{'id': 'X'}, {'id': 'Y'}]},
                     'attributes': {'observation': [{'id': 'FLAG', 'values': [{'id': 'P'}]}]}}
        raw = {'data': {'structures': [{}, structure], 'dataSets': [{'structure': 1, 'observations': {'0': [None, '5', 0]}}]}}
        row = ukrstat.decode(raw)[0]
        self.assertEqual((row['TIME_PERIOD'], row['X'], row['Y'], row['FLAG']), ('2024-Q1', None, '5', 'P'))

    def test_local_codelist_overrides_concept(self):
        data = {'conceptSchemes': [{'agencyID': 'A', 'id': 'CS', 'version': '1.0.0', 'concepts': [
            {'id': 'C', 'coreRepresentation': {'enumeration': 'Codelist=A:INHERITED(1.0.0)'}}]}],
                'codelists': [{'agencyID': 'A', 'id': 'LOCAL', 'version': '1.0.0', 'codes': [{'id': 'chosen'}]}]}
        dsd = {'dataStructureComponents': {'dimensionList': {'dimensions': [
            {'id': 'D', 'position': 0, 'conceptIdentity': 'Concept=A:CS(1.0.0).C',
             'localRepresentation': {'enumeration': 'Codelist=A:LOCAL(1.0.0)'}}]}}}
        self.assertEqual(ukrstat.components(data, dsd)[0]['codes'], [{'id': 'chosen'}])

    def test_delta_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Delta'):
            ukrstat.decode({'data': {'structures': [], 'dataSets': [{'action': 'Delete'}]}})

    def test_filters_use_full_dates_and_reject_unknown_codes(self):
        comps = [{'id': 'FREQ', 'codes': [{'id': 'A'}]}]
        args = Namespace(select=['FREQ=A'], start='2020-01-01', end='2024-12-31')
        self.assertEqual(ukrstat.filters(args, comps), {'c[FREQ]': 'A', 'c[TIME_PERIOD]': 'ge:2020-01-01+le:2024-12-31'})
        args.select = ['FREQ=X']
        with self.assertRaisesRegex(ValueError, 'Unknown code'):
            ukrstat.filters(args, comps)

    def test_recorded_monthly_periods_remain_intact(self):
        raw = json.loads((FIXTURES / 'wheat-prices-monthly.json').read_text(encoding='utf-8'))
        rows = ukrstat.decode(raw)
        self.assertEqual(len(rows), 11)
        self.assertEqual({r['TIME_PERIOD'] for r in rows}, {f'2024-M{i:02}' for i in range(1, 12)})


if __name__ == '__main__':
    unittest.main()
