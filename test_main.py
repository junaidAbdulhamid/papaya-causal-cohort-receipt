import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BASE=Path(__file__).resolve().parent
DEMO=json.loads((BASE/"demo.json").read_text())

def run(data=None, raw=None):
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/"case.json"
        p.write_text(raw if raw is not None else json.dumps(data))
        out=subprocess.run([sys.executable,str(BASE/"main.py"),str(p)],capture_output=True,text=True)
        assert not out.stderr,out.stderr
        return out.returncode,json.loads(out.stdout)

def minimal():
    d=copy.deepcopy(DEMO)
    d["case_ids"]=d["case_ids"][:1]
    d["baseline"]=d["baseline"][:1]
    d["candidate"]=d["candidate"][:1]
    return d

class ReceiptTests(unittest.TestCase):
    def test_demo(self):
        code,out=run(DEMO)
        self.assertEqual(code,1)
        self.assertEqual(out["descriptive_complete_pairs"],{"matched":5,"baseline_passed":2,"candidate_passed":4})
        self.assertEqual(out["controlled_pairs"],{"matched":3,"baseline_passed":2,"candidate_passed":2})
        self.assertEqual(out["regressed_cases"],["reserve-book"])
    def test_ready(self): self.assertEqual(run(minimal())[0],0)
    def test_each_confound(self):
        for key in ("model","tool_contract","case_revision","rubric","environment"):
            with self.subTest(key=key):
                d=minimal(); d["candidate"][0][key]="changed"
                code,out=run(d)
                self.assertEqual(code,1)
                self.assertEqual(out["cases"][0]["issues"],["changed_"+key])
    def test_missing_candidate(self):
        d=minimal(); d["candidate"]=[]
        self.assertEqual(run(d)[1]["cases"][0]["issues"],["missing_pair"])
    def test_unknown_candidate(self):
        d=minimal(); d["candidate"][0]["passed"]=None
        self.assertEqual(run(d)[1]["cases"][0]["issues"],["outcome_unknown"])
    def test_unexpected(self):
        d=minimal(); row=copy.deepcopy(d["candidate"][0]); row["case_id"]="unexpected"; d["candidate"].append(row)
        self.assertEqual(run(d)[1]["unexpected_cases"],["unexpected"])
    def test_prompt_mismatch(self):
        d=minimal(); d["candidate"][0]["prompt"]="p3"
        self.assertEqual(run(d)[1]["cases"][0]["issues"],["prompt_revision_mismatch"])
    def test_regression(self):
        d=minimal(); d["baseline"][0]["passed"]=True; d["candidate"][0]["passed"]=False
        self.assertEqual(run(d)[1]["regressed_cases"],["find-title"])
    def test_tie(self):
        d=minimal(); d["baseline"][0]["passed"]=True
        self.assertEqual(run(d)[0],1)
    def test_duplicates(self):
        d=minimal(); d["candidate"].append(d["candidate"][0]); self.assertEqual(run(d)[0],2)
        d=minimal(); d["case_ids"].append(d["case_ids"][0]); self.assertEqual(run(d)[0],2)
    def test_invalid(self):
        for raw in ('[]','not json','{"a":NaN}','{"a":0,"a":1}','['*15000+'0'+']'*15000):
            with self.subTest(raw=raw[:40]): self.assertEqual(run(raw=raw)[0],2)
    def test_integer_not_bool(self):
        d=minimal(); d["candidate"][0]["passed"]=1
        self.assertEqual(run(d)[0],2)

if __name__=="__main__": unittest.main()
