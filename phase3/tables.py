"""Render aggregate test tables from independently checked benchmark CSV files."""
from collections import defaultdict
from statistics import mean
from pathlib import Path

from phase3.prepare import DEST, read
from phase3.coverage import require
from phase3.verify import table
from robustness.common import sha256, write_atomic, write_csv
from scripts.seed_metrics import GRID

NAMES = {"berturk":"BERTurk","electra":"ELECTRA","turkishbertweet":"TurkishBERTweet","char-svm":"Karakter SVM"}
ARMS = ("A","B","C","D","guard","G","E")
PANEL = DEST/"evaluation"
KINDS = {"ascii":"ASCII","delete":"Harf silme","insert":"Harf ekleme","repeat":"Harf tekrarı"}


def Turkish(value,digits=2,*,signed=False):
    number=float(value)*100
    if abs(number)<0.5*10**-digits:
        number=0
    return format(number,("+" if signed else "")+"."+str(digits)+"f").replace(".",",").replace("-","−")


def checked(split,name):
    p=PANEL/split/(name+".csv")
    verified=read(DEST/f"verified_{split}.json")
    require(sha256(p)==verified["aggregate_files"][p.name], f"Changed aggregate file {p}")
    return table(p)


def render():
    grid={(r["model"],r["arm"]):r for r in checked("test","grid")}
    internal={(r["model"],r["arm"],r["panel"]):r for r in checked("test","conditions")}
    outer={(r["model"],r["arm"],r["panel"]):r for r in checked("external","conditions")}
    joint=defaultdict(list)
    for row in checked("test","joint"):
        joint[row["model"],row["arm"]].append(float(row["all_correct"]))
    data=[]
    doc=["# 3. aşama · Tam test tabloları","",
         "Tüm macro-F1 ve doğruluk değerleri 100 üzerinden verildi. ± üç eğitim tohumunun örnek standart sapmasını gösterir. "
         "Özgün ve gürültülü sütunları FSMTSAD testine aittir. Dış ham ve dış düzenlenmiş sütunları 765 TRSAv1 yorumunun aynı kaynak etiketleriyle hesaplandı.",
         "","[Ana sonuçlar](ucuncu_asama.md) · [Deney protokolü](ikinci_asama.md)","",
         "## Model ve yöntemler","",
         "A özgün eğitim, B rastgele artırma, C gözlenen hata dağılımı, D standart düzeltme, guard korumalı düzeltme, "
         "G korumalı logit birleşimi, E ASCII dönüşümü olmadan artırma. G, SVM'ye uygulanmaz.","",
         "| Model | Kol | Özgün | Gürültülü | Dış ham | Dış düzenlenmiş | Beşinde doğru (%) |",
         "|---|---|---:|---:|---:|---:|---:|"]
    def spread(r,metric,sd):
        return Turkish(r[metric])+" ± "+Turkish(r[sd])
    for m,label in NAMES.items():
        for a in ARMS:
            if m=="char-svm" and a=="G":
                continue
            g=grid[m,a]
            clean=internal[m,a,"original"]
            natural=outer[m,a,"external/main"]
            full=mean(joint[m,a])
            require(len(joint[m,a])==3 and int(natural["n"])==765 and int(clean["n"])==1561,"Wrong denominator")
            data.append(dict(model=m,arm=a,clean_f1=clean["f1"],clean_sd=clean["sd"],grid_f1=g["grid_f1"],
                             grid_sd=g["grid_sd"],clean_minus_grid=g["drop"],external_f1=natural["f1"],
                             external_sd=natural["sd"],external_edited_f1=natural["base_f1"],all_correct=full))
            doc.append(f"| {label} | {a} | {spread(clean,'f1','sd')} | {spread(g,'grid_f1','grid_sd')} | "
                       f"{spread(natural,'f1','sd')} | {Turkish(natural['base_f1'])} | {Turkish(full)} |")
    doc.extend(["","Gürültülü sütunu 12 koşulun eşit ağırlıklı ortalamasıdır. Beşinde doğru, aynı konumdaki dört bozulma ve özgün "
                "metinde birlikte doğruluk oranıdır. Yalnızca eşleştirilebilen kaynakları içerir.","",
                "## Hata türü ve hedef doz","",
                "A kolu için her hücre tüm test metinlerini kapsar. Değişen sayısı gerçekten en az bir değişiklik uygulanan metinleri gösterir. "
                "Hedef doz uygun sözcükler üzerinden tanımlanır.","",
                "| Hata | Doz | Değişen / toplam | BERTurk | ELECTRA | TurkishBERTweet | Karakter SVM |",
                "|---|---:|---:|---:|---:|---:|---:|"])
    for panel in GRID:
        kind,rate=panel.split("/")[1].split("-")
        changed=internal["berturk","A",panel.replace("grid/","changed/")]["n"]
        line=" | ".join(Turkish(internal[m,"A",panel]["f1"]) for m in NAMES)
        doc.append(f"| {KINDS[kind]} | %{int(rate)} | {changed} / 1561 | {line} |")
    doc.extend(["","## Eşleştirilmiş farklar","",
                "Etki ilk yöntem eksi ikinci yöntemdir. Güven aralıkları 10.000 eşleştirilmiş grup bootstrap çekilişinden "
                "hesaplanan tekil %95 aralıklardır. İki yönlü p değerleri 10.000 grup değiş tokuşuna dayanır. "
                "Holm düzeltmesi her model ve panel içinde ayrı uygulanır. Tek birincil sınama, dış veride BERTurk C − B için ham p değerini kullanır."])
    for split,title in (("external","TRSAv1 · Ham macro-F1"),("test","FSMTSAD · Gürültülü macro-F1 ortalaması")):
        rows=checked(split,"tests")
        doc.extend(["","### "+title,"","| Model | Fark | Puan | %95 aralık | p | Holm p |","|---|---|---:|---:|---:|---:|"])
        for m,label in NAMES.items():
            for r in rows:
                if r["model"]!=m:
                    continue
                ci=Turkish(r["low"],signed=True)+" ile "+Turkish(r["high"],signed=True)
                p,q=(format(float(r[k]),".4f").replace(".",",") for k in ("p","p_holm"))
                pair=r["contrast"].replace("-"," − ")
                doc.append(f"| {label} | {pair} | {Turkish(r['delta'],signed=True)} | {ci} | {p} | {q} |")
    require(len(data)==27,"Incomplete table")
    write_csv(DEST/"overview.csv",list(data[0]),data)
    write_atomic(Path("docs/ucuncu_asama_tablolari.md"),lambda f:f.write("\n".join(doc)+"\n"))


if __name__=="__main__":
    render()
