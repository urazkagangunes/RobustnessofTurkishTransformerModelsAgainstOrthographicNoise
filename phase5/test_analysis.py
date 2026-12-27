"""Small exact checks plus optional integrity checks on the completed phase-5 run."""
import unittest
import numpy as np

from phase5.inference import Groups, transition, compare, adjust
from phase5.review import kappa
from phase5.study import REPORT, indexed
from phase5.run import load_results


def macro(y,p):
    hits = [sum(t==k and v==k for t,v in zip(y,p,strict=True)) for k in range(3)]
    return sum(2*n/max(1,list(y).count(k)+list(p).count(k)) for k,n in enumerate(hits))/3


class Estimation(unittest.TestCase):
    def test_group_weight_is_shared_across_repeats(self):
        g=Groups(["x","x","y"],draws=3)
        g.weights[:]=[[2,0],[1,1],[0,2]]
        np.testing.assert_allclose(g.means(np.array([1.,0.,1.]))[:,0],[.5,2/3,1.])

    def test_exact_pair_and_swap(self):
        y=np.array([0,0,1,2])
        x=np.array([0,1,1,2])
        z=np.array([1,0,0,2])
        g=Groups([0,0,1,1],draws=4,swaps=True)
        g.weights[:]=[[2,0],[1,1],[1,1],[0,2]]
        g.swaps[:]=[[0,0],[1,0],[0,1],[1,1]]
        a,b=[g.score(y,p[:,None,None]) for p in (x,z)]
        r=compare(g,a,b,[1])
        expected=macro(y,x)-macro(y,z)
        self.assertAlmostEqual(r["delta"],expected)
        extreme=0
        for swap in g.swaps:
            mask=swap[g.index].astype(bool)
            d=macro(y,np.where(mask,z,x))-macro(y,np.where(mask,x,z))
            extreme+=int(abs(d)>=abs(expected)-1e-12)
        self.assertEqual(r["p"],(extreme+1)/5)
        self.assertAlmostEqual(a.draws[0,0],macro(y[:2],x[:2]))

    def test_per_seed_mean_and_invalid(self):
        y=np.array([0,1,2])
        p=np.array([[0,0],[1,0],[3,0]])
        score=Groups([1,2,3],draws=20).score(y,p[:,:,None])
        self.assertAlmostEqual(score.mean[0],(2/3+1/6)/2)
        self.assertAlmostEqual(score.seeds[0,0],2/3)

    def test_changed_mask_and_empty_category(self):
        y=np.array([0,1,2,1])
        pred=np.array([0,1,2,2])[:,None,None]
        g=Groups([0,1,2,3],draws=20)
        self.assertAlmostEqual(g.score(y,pred,np.array([[1],[1],[1],[0]],bool)).mean[0],1.)
        self.assertRaises(ValueError,g.score,y,pred,np.zeros((4,1),bool))
        self.assertRaises(ValueError,g.score,y,pred+4)

    def test_zero_net_effect_can_hide_errors(self):
        y=np.array([0,1,2,0])
        counts=transition(y,np.array([0,0,0,0]),np.array([1,1,1,0]))
        self.assertEqual(list(counts.sum(0)),[3,1,1,1])

    def test_holm_in_original_order_with_ties(self):
        rows=[dict(p=x) for x in (.3,.01,.01,.02)]
        adjust(rows)
        np.testing.assert_allclose([r["p_holm"] for r in rows],[.3,.04,.04,.04])

    def test_kappa_and_undefined_margin(self):
        self.assertAlmostEqual(kappa(np.eye(4))[1],1)
        self.assertAlmostEqual(kappa(np.ones((4,4)))[1],0)
        self.assertRaises(ValueError,kappa,np.diag([3,0,0,0]))

    def test_reject_duplicates_and_single_group(self):
        self.assertRaises(ValueError,indexed,[dict(id=2),dict(id=2)],"id")
        self.assertRaises(ValueError,Groups,[1,1])


@unittest.skipUnless((REPORT/"verified.json").exists(),"Run phase5.run first")
class Results(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=load_results()

    def test_units_and_families(self):
        rows=self.data["contrasts"]
        main,=[r for r in rows if r["role"]=="primary"]
        self.assertEqual((main["split"],main["model"],main["contrast"]),("external","berturk","C-B"))
        self.assertAlmostEqual(float(main["delta"]),-.0035375375089611305)
        for r in rows:
            self.assertEqual(int(r["family_size"]),5 if r["model"]=="char-svm" else 6)
            self.assertEqual(int(r["groups"]),899 if r["split"]=="test" else 765)
            self.assertLessEqual(float(r["p"]),float(r["p_holm"]))
            self.assertAlmostEqual(float(r["left"])-float(r["right"]),float(r["delta"]))
        self.assertEqual({r["groups"] for r in self.data["shared_tests"]},{"300"})

    def test_invariance_and_changes(self):
        for r in self.data["performance"]:
            self.assertAlmostEqual(float(r["flip"]),sum(float(r[k]) for k in ("harmed","helped","wrong_to_wrong")))
            self.assertAlmostEqual(float(r["loss_delta"]),float(r["base"])-float(r["score"]))
        self.assertTrue(all(int(r["n"])==int(r["changed"]) for r in self.data["noise"] if r["subset"]=="changed"))

    def test_human_references_kept_separate(self):
        rows=self.data["review"]
        self.assertTrue(all(r["n"]=="93" for r in rows if r["role"]=="main"))
        self.assertTrue(all(r["metric"]=="accuracy" for r in rows if r["role"]=="diagnostic" and r["reference"]=="human"))
        pooled,=[r for r in self.data["agreement"] if r["role"]=="pooled"]
        self.assertEqual((pooled["pairs"],pooled["decisions"],pooled["matched"]),("175","350","289"))

    def test_class_effects_and_baseline_contrasts(self):
        effects=indexed(self.data["contrasts"],"model","contrast","split")
        paired=indexed(self.data["paired_baseline"],"model","contrast","split")
        for r in self.data["adjusted"]:
            key=r["model"],"C-B","external"
            by_label=[float(row["delta"]) for row in self.data["class_effects"] if row["model"]==key[0]]
            self.assertEqual(len(by_label),3)
            self.assertAlmostEqual(np.mean(by_label),float(effects[key]["delta"]))
            for stat in ("low","high","delta"):
                self.assertAlmostEqual(float(paired[key]["net_"+stat]),float(r[stat]))

    def test_report_connected_to_current_numbers(self):
        from phase5.package import render
        from phase5.report import appendix
        from phase5.figures import pt,fmt
        body=render()
        self.assertEqual(body.count("<svg "),3)
        self.assertNotIn("<script",body)
        self.assertNotIn("row_id",body)
        self.assertIn("Kök",appendix(self.data))
        main,=[r for r in self.data["contrasts"] if r["role"]=="primary"]
        narrative=body.split('<article id="tables">')[0]
        for value in (pt(main["left"]),pt(main["right"]),pt(main["delta"]),fmt(main["p"],4)):
            self.assertIn(value,narrative)
        self.assertEqual(sum(float(r["p_holm"])<.05 for r in self.data["contrasts"]),0)
        self.assertEqual(sum(float(r["p_holm"])<.05 for r in self.data["shared_tests"]),7)
