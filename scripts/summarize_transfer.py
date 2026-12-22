"""Rebuild aggregate scores and paired confidence intervals for available complete arms."""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from robustness.common import read_rows, sha256, write_atomic, write_csv
from robustness.report import statistics

FOCUS = ("original","matched/ascii","morph/root","morph/suffix","negated/root",
         "negated/negation","negated/suffix","external/provisional")
CONTRASTS = (("C","B","external/provisional"),("C","A","original"),
             ("B","A","external/provisional"),("B","A","original"),
             ("C","A","external/provisional"),
             ("C","E","matched/ascii"),("E","A","matched/ascii"),
             ("D","A","external/provisional"),("guard","D","external/provisional"),
             ("G","guard","external/provisional"),
             ("G","D","external/provisional"),("G","A","original"),
             ("G","A","external/provisional"))


def comparison(left, right, n_boot=10000, adjust_for_base=False):
    """Group bootstrap of paired macro-F1 differences, averaged across common seeds."""
    keys = [(r["row_id"],r["group"],r["truth"]) for r in left[0]]
    if len({x[0] for x in keys}) != len(keys):
        raise ValueError("Repeated row in a paired panel")
    if not keys or len(left) != len(right) or any(
        [(r["row_id"],r["group"],r["truth"]) for r in runs]!=keys for runs in left+right):
        raise ValueError("Pairing or truth mismatch")
    _,groups=np.unique([x[1] for x in keys],return_inverse=True)
    size=int(groups.max()+1)
    n_sides=4 if adjust_for_base else 2
    counts=np.zeros((size,len(left)*n_sides,3,4))
    for k,run in enumerate(left+right):
        np.add.at(counts[:,k],(groups,[r["truth"] for r in run],[r["pred"] for r in run]),1)
        if adjust_for_base:
            np.add.at(counts[:,k+2*len(left)],(groups,[r["truth"] for r in run],
                                                [r["base"] for r in run]),1)
    def delta(total):
        f1=statistics(total)[...,0]
        f1=f1.reshape((*f1.shape[:-1],n_sides,len(left))).mean(-1)
        diff=f1[...,0]-f1[...,1]
        return diff-(f1[...,2]-f1[...,3]) if adjust_for_base else diff
    rand=np.random.default_rng(20261221)
    samples=[]
    for i in range(0,n_boot,128):
        batch=min(n_boot-i,128)
        picks=rand.integers(0,size,(batch,size))
        weights=np.zeros((batch,size))
        np.add.at(weights,(np.arange(batch)[:,None],picks),1)
        totals=weights @ counts.reshape(size,-1)
        samples.extend(delta(totals.reshape(batch,-1,3,4)))
    low, high = np.quantile(samples,[.025,.975])
    return dict(delta=float(delta(counts.sum(0))),ci_low=low,ci_high=high,
                groups=size,n=len(keys),bootstrap=n_boot)


def collect(root, encoder, n_boot=10000):
    scores=defaultdict(lambda:defaultdict(dict))
    preds=defaultdict(lambda:defaultdict(dict))
    signatures=set()
    for path in sorted((root/"scores").glob(f"{encoder}-*/*.meta.json")):
        meta=json.loads(path.read_text(encoding="utf-8"))
        arm,seed=meta["arm"],meta["seed"]
        if meta["encoder"] != encoder or seed in scores[arm]:
            raise ValueError("Incompatible or duplicate prediction")
        signatures.add((meta["bundle"],meta["split"],meta["epochs"]))
        if len(signatures)!=1:
            raise ValueError("Incompatible benchmark or epoch count")
        file=path.parent/f"{arm}.jsonl"
        if meta["predictions_sha256"] != sha256(file):
            raise ValueError("Modified predictions")
        for row in read_rows(file):
            if row["panel"] in FOCUS:
                preds[arm][row["panel"]].setdefault(seed,[]).append(row)
        with (path.parent/f"{arm}.csv").open(encoding="utf-8",newline="") as stream:
            scores[arm][seed]={r["panel"]:r for r in csv.DictReader(stream)}
    if not scores:
        return
    result,comparisons=[],[]
    for arm, entries in sorted(scores.items()):
        for panel in next(iter(entries.values())):
            rows=[x[panel] for x in entries.values()]
            stats=dict(arm=arm,panel=panel,seeds=" ".join(map(str,sorted(entries))),n=rows[0]["n"])
            for key in ("base_f1","f1","drop","accuracy","negative","neutral","positive",
                        "flips","harmed","corrected","wrong_to_wrong"):
                stats[key]=float(np.mean([float(r[key]) for r in rows]))
            stats["seed_sd"]=float(np.std([float(r["f1"]) for r in rows],ddof=1)) if len(rows)>1 else ""
            result.append(stats)
    for a,b,panel in CONTRASTS:
        x,y=preds[a][panel],preds[b][panel]
        seeds=sorted(x.keys()&y.keys())
        if not seeds:
            continue
        res=comparison([x[i] for i in seeds],[y[i] for i in seeds],n_boot)
        comparisons.append(dict(contrast=a+"-"+b,panel=panel,seeds=" ".join(map(str,seeds)),**res))
        if (a,b,panel)==("C","B","external/provisional"):
            adjusted=comparison([x[i] for i in seeds],[y[i] for i in seeds],n_boot,True)
            comparisons.append(dict(contrast="C-B",panel="external/adjusted",
                                     seeds=" ".join(map(str,seeds)),**adjusted))
    # Only compare root, negation and suffix on the same source IDs.
    for a,b in (("morph/root","morph/suffix"),("negated/negation","negated/root"),
                ("negated/negation","negated/suffix")):
        x,y=preds["A"][a],preds["A"][b]
        seeds=sorted(x.keys()&y.keys())
        if seeds:
            res=comparison([x[i] for i in seeds],[y[i] for i in seeds],n_boot)
            comparisons.append(dict(contrast="A",panel=a+" - "+b,
                                    seeds=" ".join(map(str,seeds)),**res))
    target=root/"summary"
    write_csv(target/(encoder+".csv"),list(result[0]),result)
    if comparisons:
        write_csv(target/(encoder+"-contrasts.csv"),list(comparisons[0]),comparisons)
    report=[f"# {encoder} doğrulama ve dış pilot", "",
            *(["TurkishBERTweet için Türkçe küçük harf dönüşümü ve 128 token sınırı uygulandı. "
               "Tek tohumlu sonuçlar pilot ölçümüdür.",""] if encoder == "turkishbertweet" else []),
            "A özgün eğitim, B rastgele artırma, C ayrı derlemde gözlenen tür sıklıklarıyla artırma, "
            "D standart düzeltme, E eğitimde ASCII dönüşümünü dışarıda bırakan artırma. "
            "guard biçimbilimsel koruma, G korumalı düzeltmenin token sayısına göre özgün tahminle birleşimidir.","",
            "Yüzde ölçeğinde macro-F1. F, doğal yazım adaylarının bulunduğu dış paneldir. "
            "Bu tablo kaynak etiketlerini korur. İnsan denetimi ayrı raporlanır. "
            "Tablo tamamlanan koşularla otomatik güncellenir. Farklı tohum sayılı satırları sıralamayın.","",
            "| Kol | Tohumlar | Özgün | Tek ASCII | Kök | Ek | Olumsuzluk | F ham | F düzeltilmiş |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for arm in sorted(scores):
        m={r["panel"]:r for r in result if r["arm"]==arm}
        values=[m[k]["f1"] for k in ("original","matched/ascii","morph/root","morph/suffix",
                                       "negated/negation","external/provisional")]
        values.append(m["external/provisional"]["base_f1"])
        report.append(f'| {arm} | {m["original"]["seeds"]} | '+
                      " | ".join(f"{v*100:.2f}".replace(".",",") for v in values)+" |")
    report.extend(["","Kök ve ek için 1.387 metin, olumsuzluk için 105 metin kullanıldı. "
                   "Üç bölgenin eşleştirilmiş sonuçları aşağıda. F'de 300 çiftin 282'si yalnız Türkçe harf onarımı içeriyor.",
                   "","### Aynı 105 metinde üç konum","","| Kol | Başlangıç | Kök | Olumsuzluk | Diğer ek |",
                   "|---|---:|---:|---:|---:|"])
    for arm in sorted(scores):
        m={r["panel"]:r for r in result if r["arm"]==arm}
        arr=[m["negated/root"]["base_f1"]]+[m["negated/"+k]["f1"] for k in ("root","negation","suffix")]
        report.append(f"| {arm} | "+" | ".join(f"{n*100:.2f}".replace(".",",") for n in arr)+" |")
    report.extend(["","### Eklenen hataların etkisi","",
                   "12 hücrenin ve tek konumlu dört müdahalenin eşit ağırlıklı ortalamaları. "
                   "Kayıp, aynı kaynakların özgün macro-F1 puanından bozulmuş puanın çıkarılmasıdır. "
                   "Pozitif kayıp performansın düştüğünü gösterir.","",
                   "| Kol | 12 koşul F1 | Kayıp (puan) | Ortak konum F1 | Kayıp (puan) |",
                   "|---|---:|---:|---:|---:|"])
    for arm in sorted(scores):
        arr=[np.mean([r[key] for r in result if r["arm"]==arm and r["panel"].startswith(prefix)])
             for prefix in ("grid/","matched/") for key in ("f1","drop")]
        report.append(f"| {arm} | "+" | ".join(f"{n*100:.2f}".replace(".",",") for n in arr)+" |")
    report.extend([
                   "",f"## Eşleştirilmiş farklar ({n_boot} grup bootstrap örneklemi)","",
                   "Farklar yüzde puan cinsinden. Aralıklar ortak tohumlar üzerinden örnekleme belirsizliğini gösterir. "
                   "Çoklu karşılaştırmalar keşifseldir. external/adjusted satırında ham C-B farkından "
                   "aynı çiftlerin düzeltilmiş C-B farkı çıkarılır. Pozitif sonuç C için daha az kayıp gösterir.","",
                   "| Karşılaştırma | Panel | Tohumlar | Fark | %95 aralık |","|---|---|---|---:|---:|"])
    for r in comparisons:
        vals=[f"{100*r[f]:.3f}".replace(".",",") for f in ("delta","ci_low","ci_high")]
        report.append(f'| {r["contrast"]} | {r["panel"]} | {r["seeds"]} | {vals[0]} | '
                      f'[{vals[1]} ile {vals[2]}] |')
    write_atomic(target/(encoder+".md"),lambda f:f.write("\n".join(report)+"\n"))
    print(encoder,len(result),"panels",len(comparisons),"contrasts")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,default=Path("results/six_v1"))
    parser.add_argument("--encoders",nargs="+",default=["char-svm","berturk","electra"])
    args=parser.parse_args()
    for encoder in args.encoders:
        collect(args.out,encoder)
