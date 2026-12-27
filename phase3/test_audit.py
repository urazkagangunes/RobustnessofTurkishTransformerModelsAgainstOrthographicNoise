import tempfile
import unittest
from collections import Counter
from pathlib import Path

from phase3.verify import macro, check_one
from robustness.common import write_rows, write_csv


class CheckScores(unittest.TestCase):
    def test_macro_counts_all_three_classes(self):
        self.assertEqual(macro(Counter({(0,0):2,(1,1):2})), (2/3,1))
        self.assertEqual(macro(Counter({(0,1):1,(1,2):1,(2,0):1})), (0,0))
        self.assertRaises(ValueError,macro,Counter())

    def setUp(self):
        self.folder=tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path=Path(self.folder.name)/"A.jsonl"
        self.refs={k:[("r","g",0)] for k in ("original","grid/ascii-05")}
        self.rows=[dict(panel=k,row_id="r",group="g",truth=0,base=0,pred=0) for k in self.refs]
        stats=[dict(panel=k,n=1,f1=1/3,accuracy=1,base_f1=1/3) for k in self.refs]
        write_csv(self.path.with_suffix(".csv"),list(stats[0]),stats)

    def test_crosscheck_projection(self):
        write_rows(self.path,self.rows)
        self.assertEqual(check_one(self.path,self.refs,{("original","r"):"negative"})[1],2)
        with self.assertRaises(ValueError):
            check_one(self.path,self.refs,{("original","r"):"positive"})

    def test_reject_broken_identity_or_base(self):
        for update in ({"group":"other"},{"truth":1},{"base":1},{"pred":3},{"row_id":"other"},{"pred":2}):
            with self.subTest(update=update):
                write_rows(self.path,[self.rows[0],dict(self.rows[1],**update)])
                with self.assertRaises(ValueError):
                    check_one(self.path,self.refs,None)

    def test_reject_incomplete_duplicate_or_pilot(self):
        for variant in (self.rows[:1],self.rows+self.rows,[dict(self.rows[0],panel="external/provisional")]):
            write_rows(self.path,variant)
            with self.assertRaises(ValueError):
                check_one(self.path,self.refs,None)
