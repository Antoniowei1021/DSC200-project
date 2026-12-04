"""Acceptance and failure cases not covered by the original M2 tests."""
import hashlib
import os
import sqlite3
import statistics
import tempfile
from pathlib import Path
import unittest

import numpy as np
import pandas as pd
from ucsd_rentals.data import load_snapshot, prepare_data, group_summary
from ucsd_rentals.filtering import filter_listings

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'data/frozen/ucsd_rentals_2026-11-16_102139_PT/rentals.sqlite'

class M3AcceptanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = load_snapshot(DB)
        cls.prepared = prepare_data(cls.source)

    def test_source_rejects_missing_and_duplicate_ids(self):
        for values in [['a', None], ['a', 'a']]:
            with self.subTest(values=values), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / 'bad.sqlite'
                with sqlite3.connect(path) as conn:
                    pd.DataFrame({'id':values}).to_sql('listings',conn,index=False)
                before = path.read_bytes()
                with self.assertRaisesRegex(ValueError, 'IDs'):
                    load_snapshot(path)
                self.assertEqual(path.read_bytes(), before)

    def test_corrupt_database_fails_without_writing(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'bad.sqlite'
            path.write_bytes(b'not a SQLite database')
            before = path.read_bytes()
            with self.assertRaises((sqlite3.DatabaseError, pd.errors.DatabaseError)):
                load_snapshot(path)
            self.assertEqual(path.read_bytes(), before)

        # Exercise actual filesystem denial on the supported macOS/Linux users.
        if os.name == 'posix' and os.geteuid() != 0:
            with self.subTest(source='permission_denied'), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / 'unreadable.sqlite'
                with sqlite3.connect(path) as db:
                    pd.DataFrame({'id': ['a']}).to_sql('listings', db, index=False)
                before = path.read_bytes()
                original_mode = path.stat().st_mode
                try:
                    path.chmod(0)
                    with self.assertRaises(sqlite3.OperationalError):
                        load_snapshot(path)
                finally:
                    path.chmod(original_mode)
                self.assertEqual(path.read_bytes(), before)

    def test_bad_numeric_data_is_flagged_not_silently_deleted(self):
        sample = self.source.iloc[:4].copy()
        for col in ['price','squareFootage','latitude']:
            sample[col] = sample[col].astype(object)
        sample.loc[sample.index[0],'price'] = 'not a price'
        sample.loc[sample.index[1],'squareFootage'] = -10
        sample.loc[sample.index[2],'latitude'] = 91
        sample.loc[sample.index[3],'price'] = np.inf
        out = prepare_data(sample)
        self.assertEqual(len(out),4)
        self.assertFalse(out.iloc[0].eligible_for_rent_analysis)
        self.assertTrue(out.iloc[1].eligible_for_rent_analysis)
        self.assertFalse(out.iloc[1].eligible_for_area_analysis)
        self.assertFalse(out.iloc[2].coordinates_valid)
        self.assertFalse(out.iloc[3].eligible_for_rent_analysis)

    def test_all_summary_statistics_against_known_fixture(self):
        frame = pd.DataFrame({'group':['a']*5,'monthly_rent_usd':[100,200,300,400,None]})
        row = group_summary(frame,'group').iloc[0]
        for key,value in {'n_records':5,'n_valid':4,'n_missing':1,'mean':250,'median':250,'q1':175,'q3':325,'min':100,'max':400}.items():
            self.assertEqual(row[key],value,key)

    def test_real_filter_matches_independent_sql(self):
        with sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True) as db:
            expected = db.execute('SELECT id, price FROM listings WHERE price <= 3000 AND bedrooms = 1 AND distanceToCampusMiles <= 3 ORDER BY id').fetchall()
        actual = filter_listings(self.prepared,max_monthly_rent=3000,bedrooms=1,max_distance_miles=3)
        self.assertEqual(actual.id.tolist(),[r[0] for r in expected])
        self.assertEqual(len(actual),108)
        self.assertEqual(statistics.median(r[1] for r in expected),2500)

    def test_preparation_preserves_input_and_raw_columns(self):
        before = self.source.copy(deep=True)
        digest = hashlib.sha256(DB.read_bytes()).hexdigest()
        prepared = prepare_data(self.source)
        pd.testing.assert_frame_equal(self.source,before)
        pd.testing.assert_frame_equal(prepared[self.source.columns],before)
        self.assertEqual(hashlib.sha256(DB.read_bytes()).hexdigest(),digest)

    def test_source_types_and_ranges(self):
        f = self.source
        for column in ['price','bedrooms','bathrooms','latitude','longitude','distanceToCampusMiles']:
            values = pd.to_numeric(f[column],errors='coerce')
            self.assertTrue(np.isfinite(values).all(),column)
        self.assertTrue((f.price>0).all())
        self.assertTrue((f.bedrooms>=0).all())
        self.assertTrue((f.bedrooms%1==0).all())
        self.assertTrue((f.bathrooms>=0).all())
        self.assertTrue(f.latitude.between(-90,90).all())
        self.assertTrue(f.longitude.between(-180,180).all())
        self.assertTrue(f.distanceToCampusMiles.between(0,10).all())
        self.assertTrue((f.squareFootage.dropna()>0).all())
