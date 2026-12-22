import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from robustness.common import write_json, sha256
from robustness.transfer import (Corrector, KINDS, common_probes, morphology_probes,
                                 paired_training, parse_boundaries, protected_change, check_bundle)
from scripts.prepare_transfer import independent, propose
from scripts.score_transfer import predict, summarize
from scripts.external_review import packets, resolve, resolve_single
from scripts.review_summary import matched_scores, review_profile
from scripts.summarize_transfer import comparison
from scripts.char_transfer import fit, vectorizer, project


class TransferTests(unittest.TestCase):
    def test_matched_control_and_leave_out(self):
        text = "Bugün işyerinde tek başına çalışıyordu."
        seen = Counter()
        for i in range(100):
            row = dict(text=text,row_id=str(i))
            results = paired_training(row,42,dict(ascii=100))
            self.assertEqual(results,paired_training(row,42,dict(ascii=100)))
            if not results:
                continue
            self.assertEqual(set(results),{"random","empirical","noascii"})
            self.assertEqual(len({r[2] for r in results.values()}),1)
            self.assertNotEqual(results["noascii"][0],"ascii")
            for kind,t,j in results.values():
                seen[kind] += 1
                self.assertNotEqual(text,t)
                self.assertEqual(t[:j],text[:j])
                self.assertEqual(t[j+{"ascii":1,"delete":0,"repeat":2,"insert":2}[kind]:],text[j+1:])
        self.assertEqual(set(seen),set(KINDS))
        self.assertEqual(common_probes(dict(text="a b #çiçek @güzellik",row_id="2")),{})

    def test_morphological_consensus(self):
        neg=("gel","gel+VERB+NEG+PAST+A3SG","VerbalRoot(gel)+Negativema(gelme)+Past(gelmedi)")
        self.assertEqual(parse_boundaries([neg,neg],"gelmedi"),(3,5))
        self.assertIsNone(parse_boundaries([neg,("gelme","+POS","")],"gelmedi"))
        self.assertIsNone(parse_boundaries([("kitap","NOUN","")],"kitabı"))
        self.assertIsNone(parse_boundaries([neg],"gelmiyor"))
        r=dict(text="Siparişim gelmedi.",row_id="id")
        probes,m=morphology_probes(r,{"gelmedi":(3,5)})
        self.assertEqual(set(probes),{"root","negation","suffix"})
        for k,s in probes.items():
            i=m["positions"][k]
            self.assertEqual(s[:i]+s[i+1:],r["text"])
            self.assertEqual(s[i],s[i+1])
        self.assertEqual(morphology_probes(r,{}),({},{}))

    def test_negation_guard_and_unknowns(self):
        known={"sıkılmıyorum","sıkılıyorum","güzel","harika"}
        self.assertTrue(protected_change("sıkılıyorum","sıkılmıyorum",known))
        self.assertTrue(protected_change("sıkılıyorum","sıkılmıyorum",{"sıkılmıyorum"}))
        self.assertTrue(protected_change("aa","bb",known))
        self.assertFalse(protected_change("guzel","güzel",known))
        c=Corrector(Counter({"güzel":10,"harika":10}))
        self.assertEqual(c.fix("Guzel @guzel #guzel"),"Güzel @guzel #guzel")
        self.assertEqual(c.fix("Guzel",lambda w,v:True),"Guzel")
        self.assertEqual(propose("Cok guzel bir urun"),"Çok güzel bir ürün")

    def test_family_exclusion_and_duplicate(self):
        def row(x): return {"text":x,"corrected":x}
        data=[row("dün gece eve geldim"),row("yep yeni harika sepet"),row("yep yeni harika sepet")]
        self.assertEqual(independent(data,["dun gece eve geldim!"]),[data[1]])

    def test_output_transitions(self):
        pairs=[("1","a",0,"a","b"),("2","b",1,"c","d"),("3","b",2,"e","f")]
        s=summarize("p",pairs,dict(a=0,b=1,c=2,d=1,e=0,f=1))
        self.assertEqual((s["harmed"],s["corrected"],s["wrong_to_wrong"]),(1,1,1))
        self.assertEqual(s["groups"],2)

    def test_fusion_abstains_without_token_gain(self):
        z={"x":np.array([1.,0,0]),"y":np.array([0,0,3.])}
        mappings={"raw":{"x":"x"},"D":{"x":"y"},"guard":{"x":"y"}}
        self.assertEqual(dict(predict("A",z,{"x":3,"y":3},mappings))["G"]["x"],0)
        self.assertEqual(dict(predict("A",z,{"x":4,"y":3},mappings))["G"]["x"],2)

    def test_manifest_detects_corruption(self):
        with TemporaryDirectory() as tmp:
            base=Path(tmp)
            bundle=base/"b"
            bundle.mkdir()
            write_json(base/"manifest.json",{})
            write_json(bundle/"x.json",{})
            write_json(bundle/"manifest.json",dict(base_manifest=sha256(base/"manifest.json"),
                                                    files={"x.json":sha256(bundle/"x.json")}))
            check_bundle(base,bundle)
            write_json(bundle/"x.json",["modified"])
            with self.assertRaises(ValueError):
                check_bundle(base,bundle)

    def test_review_privacy_coverage_and_resolution(self):
        rows=[dict(text=f"ham {i}",corrected=f"düzeltilmiş {i}",row_id=str(i),
                   label="neutral") for i in range(40)]
        responses=[]
        for r in ("A","B"):
            packet,key=packets(rows,r)
            self.assertEqual(len(packet["items"]),80)
            for item in packet["items"]:
                self.assertEqual(set(item),{"id","text"})
            for start in (0,40):
                self.assertEqual(len({key[i["id"]][0] for i in packet["items"][start:start+40]}),40)
            responses.append(dict(form=packet["form"],reviewer=r,
                                  answers={k:("positive" if int(v[0])%2 else "negative") for k,v in key.items()}))
        self.assertFalse(responses[0]["answers"].keys() & responses[1]["answers"].keys())
        decisions,report=resolve(rows,*responses)
        self.assertEqual(report["kappa"],1)
        self.assertEqual(report["counts"]["preserved"],40)
        self.assertEqual(decisions[0]["consensus"],"negative")
        _,single=resolve_single(rows,responses[0])
        self.assertEqual(single["reviewers"],1)
        self.assertIsNone(single["kappa"])
        self.assertIsNone(single["agreement"])
        with self.assertRaises(ValueError):
            resolve(rows,responses[0],responses[0])
        responses[1]["answers"].popitem()
        with self.assertRaises(ValueError):
            resolve(rows,*responses)

    def test_review_profile_counts_views_and_reviews_separately(self):
        rows = [dict(row_id=str(i), label="neutral") for i in range(3)]
        votes = [
            [["positive", "positive"], ["positive", "positive"]],
            [["neutral", "negative"], ["negative", "negative"]],
            [["neutral", "neutral"], ["uncertain", "uncertain"]],
        ]
        outcomes = [dict(row_id=str(i), decisions=v, status=s,
                         consensus="positive" if i == 0 else None)
                    for i, (v, s) in enumerate(zip(votes, ["preserved", "disagree", "uncertain"]))]
        profile = review_profile(rows, outcomes, 100)
        self.assertEqual(profile["different_within"], {"A": 1, "B": 0})
        self.assertEqual(profile["differences_with_neutral"], 3)
        self.assertEqual(profile["confusion"][1], [1, 0, 0, 2])
        self.assertEqual(profile["selected_source_by_consensus"][1], [0, 0, 1])
        self.assertEqual(profile["intervals"]["groups"], 3)
        with self.assertRaises(ValueError):
            review_profile(rows, outcomes[::-1], 10)

    def test_undefined_kappa_for_unanimous_one_class(self):
        rows = [dict(row_id="1", label="negative")]
        votes = [dict(row_id="1", decisions=[["neutral"] * 2] * 2,
                      status="preserved", consensus="neutral")]
        ci = review_profile(rows, votes, 25)["intervals"]
        self.assertIsNone(ci["kappa_ci"])
        self.assertEqual(ci["agreement_ci"], [1, 1])

    def test_matched_deltas_distinguish_raw_from_adjusted(self):
        run = [dict(row_id=str(i), group=str(i), truth=i, pred=i, base=i) for i in range(3)]
        wrong = [dict(r, pred=(r["pred"] + 1) % 3, base=(r["base"] + 1) % 3) for r in run]
        scores, contrasts = matched_scores("test", {"C": {42: run}, "B": {42: wrong}}, "source", 50)
        self.assertEqual(len(scores), 4)
        self.assertEqual(scores[0]["neutral"], 1)
        self.assertEqual([d["delta"] for d in contrasts], [1, 0])

    def test_paired_bootstrap_shared_groups(self):
        rows=[dict(row_id=str(i),group=str(i//2),truth=i%3,pred=i%3) for i in range(12)]
        out=comparison([rows],[rows],100)
        self.assertEqual((out["delta"],out["ci_low"],out["ci_high"],out["groups"]),(0,0,0,6))
        with self.assertRaises(ValueError):
            comparison([rows],[rows[::-1]],100)

    def test_fitted_character_model(self):
        examples=["korkunç","normal","harika"]*6
        transform,n=vectorizer(examples)
        weights=fit(transform(examples),[0,1,2]*6,n,24)
        self.assertEqual(project(transform(examples[:3]),weights).argmax(1).tolist(),[0,1,2])
