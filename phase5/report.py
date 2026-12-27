"""Create human-readable tables and static scientific figures from validated aggregates."""
from pathlib import Path
from robustness.common import write_atomic, write_json, sha256
from phase5.study import REPORT, MODELS, indexed, require
from phase5.run import load_results
from phase5.figures import NAMES, IMAGES, KINDS_TR, fmt, pt, effects, noise, shared

DOCS = Path("docs")
APPENDIX = DOCS/"besinci_asama_tablolari.md"
FIGURES = {"etkiler":effects,"gurultu":noise,"ortak":shared}
COLUMNS = {"external":"TRSAv1 · 765 ham yorum","test":"FSMTSAD · 12 gürültü koşulunun ortalaması"}


def effect(r, prefix="", digits=2):
    return pt(r[prefix+"delta"],digits,True)


def ci(r,prefix="",digits=2):
    return " ile ".join(pt(r[prefix+k],digits,True) for k in ("low","high"))


def spread(r,k):
    return pt(r[k])+" ± "+pt(r[k+"_sd"])


def tab(lines,columns,rows):
    lines.append("| "+" | ".join(columns)+" |")
    lines.append("|---|"+"---:|"*(len(columns)-1))
    for row in rows:
        require(len(row)==len(columns),"Column mismatch")
        lines.append("| "+" | ".join(row)+" |")
    lines.append("")


def appendix(d):
    lines=["# İstatistik ekleri · Yazım bozulmaları ve duygu analizi","",
           "[Ana rapor](besinci_asama.md) · [Protokol](ikinci_asama.md) · [Değişkenler ve yeniden üretim](besinci_asama_kontrol.md)","",
           "Macro-F1 ve oranlar 0–100 ölçeğinde, farklar puan cinsindedir. ± işareti üç sabit eğitim tohumunun örnek standart sapmasını gösterir. "
           "Aralıklar, 10.000 grup bootstrap çekilişinin %2,5 ve %97,5 yüzdelikleridir. "
           "Her aralık tek bir tahmine aittir. Farklar yuvarlanmamış değerlerden hesaplandı.","",
           "## 1. Denetimli modellerin bütün eğitim ve düzeltme kolları","",
           "A özgün eğitim, B eşit olasılıklı artırma, C gözlenen dağılımla artırma, E ise ASCII dönüşümü dışarıda bırakılarak yapılan artırmadır. "
           "D standart düzeltmeyi, guard korumalı düzeltmeyi, G ise token sayısına bağlı birleştirmeyi gösterir. D, guard ve G, A'nın modelini kullanır. SVM'de G yoktur.",""]
    scores=indexed(d["performance"],"split","model","arm")
    rows=[]
    for (split,m,a),r in scores.items():
        if split!="test":
            continue
        e=scores["external",m,a]
        rows.append([NAMES[m]+" · "+a,spread(r,"base"),spread(r,"score"),effect(r,"loss_"),
                     spread(e,"score"),spread(e,"base")])
    tab(lines,["Model ve kol","Özgün","12 koşul","Kayıp","Dış ham","Dış düzeltilmiş"],rows)
    lines+=["## 2. Önceden belirlenen 46 karşılaştırma","",
        "Farkın yönü başlıktaki ilk kol eksi ikinci koldur. 42, 43 ve 44 sütunları eşleşen tohum farklarını gösterir. "
        "Tek birincil sınama dış BERTurk C − B için ham p'dir. Diğer kararlarda ilgili model ve panel ailesinin Holm p değeri kullanılır. "
        "Birincil satırın ikincil aile düzeltmesi de gösterildi. Her modelde altı, karakter SVM'de beş karşılaştırma vardır.",""]
    for key,title in COLUMNS.items():
        lines+=["### "+title,""]
        rows=[]
        for r in d["contrasts"]:
            if r["split"]!=key:
                continue
            text=NAMES[r["model"]]+" · "+r["contrast"].replace("-"," − ")
            rows.append([("**"+text+"**" if r["role"]=="primary" else text),
                         *[pt(r["seed_"+seed],2,True) for seed in ("42","43","44")],
                         effect(r,digits=3),ci(r,digits=3),fmt(r["p"],4),fmt(r["p_holm"],4)])
        tab(lines,["Karşılaştırma","42","43","44","Fark","%95 aralık","p","Holm p"],rows)
    lines+=["## 3. Dış panelde önerilen düzeltme hesaba katıldığında","",
            "Net fark, ham C − B farkından aynı 765 yorumun düzeltilmiş sürümündeki C − B farkı çıkarılarak hesaplandı. "
            "Ham p değerleri bu ek karşılaştırmayı betimler. Sınıf sonuçları ve tek grup çıkarma incelemesi keşifseldir.",""]
    base=indexed(d["paired_baseline"],"split","model","contrast")
    summary=indexed(d["contrasts"],"split","model","contrast")
    tab(lines,["Model","Ham","Düzeltilmiş","Net fark","%95 aralık","Ham p"],
        [[NAMES[r["model"]],effect(summary["external",r["model"],"C-B"]),
          effect(base["external",r["model"],"C-B"],"base_"),effect(r),ci(r),fmt(r["p"],4)]
         for r in d["adjusted"]])
    labels={"negative":"Olumsuz","neutral":"Nötr","positive":"Olumlu"}
    tab(lines,["Model ve sınıf","n","B F1","C F1","C − B","%95 aralık"],
        [[NAMES[r["model"]]+" · "+labels[r["label"]],r["n"],pt(r["B"]),pt(r["C"]),effect(r),ci(r)] for r in d["class_effects"]])
    tab(lines,["Model","C − B","Bir grup dışarıda, en düşük","En yüksek","Yön değişimi sayısı"],
        [[NAMES[r["model"]],effect(r),pt(r["loo_min"],2,True),pt(r["loo_max"],2,True),r["sign_reversals"]] for r in d["influence"]])
    lines+=["## 4. Tam testte bozulma ve düzeltme","",
            "Kayıp = özgün macro-F1 − gürültülü macro-F1. D − A sütunları standart düzeltmenin etkisini verir. "
            "Net sütunu bu etkinin gürültülü ve özgün girdiler arasındaki farkıdır. Yeni net aralıklar keşifseldir.",""]
    rows=[]
    for m in MODELS:
        p=scores["test",m,"A"]
        b=base["test",m,"D-A"]
        rows.append([NAMES[m],effect(p,"loss_"),ci(p,"loss_"),effect(b,"base_"),
                     effect(summary["test",m,"D-A"]),effect(b,"net_"),ci(b,"net_")])
    tab(lines,["Model","A kaybı","%95 aralık","Özgün D − A","Gürültülü D − A","Net","Net %95 aralık"],rows)
    lines+=["### Müdahale türleri ve düzeyleri","",
            "Tüm sütunu 1.561 kaynağı, değişen sütunu o koşulda metni gerçekten değişen kaynakları kapsar. "
            "Her iki kayıp da kendi özgün referansına göre hesaplandı. Tabloda A kolu kullanıldı.",""]
    grid=indexed(d["noise"],"model","kind","rate","subset")
    for m in MODELS:
        lines+=["#### "+NAMES[m],""]
        rows=[]
        for (model,kind,rate,subset),r in grid.items():
            if model!=m or subset!="all":
                continue
            k=grid[m,kind,rate,"changed"]
            rows.append([KINDS_TR[kind]+" %"+rate,k["n"],k["groups"],effect(r,"loss_"),ci(r,"loss_"),
                         effect(k,"loss_"),ci(k,"loss_")])
        tab(lines,["Koşul","Değişen n","Grup","Tümünde kayıp","%95 aralık","Değişende kayıp","%95 aralık"],rows)
    lines+=["## 5. Aynı konuma dört müdahale ve biçimbilim","",
            "1.447 kaynak ve 818 grupta özgün metin ile dört sürümün tamamını doğru sınıflandırma yüzdesi verildi. "
            "Son iki sütun kolun A'ya göre farkı ve tekil aralığıdır. Koşullu hata, özgün doğruyken en az bir sürümde yanılma oranıdır.",""]
    tab(lines,["Model ve kol","Beşinde doğru","En az bir değişim","Koşullu hata","Fark","%95 aralık"],
        [[NAMES[r["model"]]+" · "+r["arm"],pt(r["all_correct"]),pt(r["any_flip"]),pt(r["loss_given_correct"]),
          effect(r,"vs_A_") if r["arm"]!="A" else "—",ci(r,"vs_A_") if r["arm"]!="A" else "—"] for r in d["joint"]])
    lines+=["### Müdahale konumlarının farkı","",
            "A kolunda ilk konum eksi ikinci konum. Değişim, özgün tahminin değişme oranıdır. Bozulma, doğru tahminin yanlışa dönme oranıdır. Her ikisinde payda alt kümedeki tüm kaynaklardır.",""]
    names={"root-suffix":"Kök − ek","negation-root":"Olumsuzluk − kök","negation-suffix":"Olumsuzluk − ek"}
    tab(lines,["Model ve konum","n","Grup","Değişim","%95 aralık","Bozulma","%95 aralık"],
        [[NAMES[r["model"]]+" · "+names[r["contrast"]],r["n"],r["groups"],effect(r,"flip_"),ci(r,"flip_"),
          effect(r,"harm_"),ci(r,"harm_")] for r in d["regions"] if r["arm"]=="A"])
    lines+=["### Sözcüğü geri kazanma","",
            "Her satır 1.447 kaynak içerir. Geri kazanım, deneme yapılan tüm hedefler arasındaki isabet oranından farklıdır. "
            "Geri kazanımın paydası 1.447, isabetin paydası ise düzeltme girişimi sayısıdır.",""]
    tab(lines,["Yöntem ve hata","Girişim","Geri kazanılan","Yanlış değişim","Geri kazanım (%)","İsabet (%)"],
        [[r["arm"]+" · "+KINDS_TR[r["kind"]],r["attempts"],r["recovered"],r["wrong_change"],pt(r["recovery"]),
          pt(r["precision"])] for r in d["restoration"]])
    lines+=["## 6. İnsan referansına duyarlılık","",
            "Aynı 93 ana yorumda insan ve kaynak etiketleriyle ölçülen ham C − B farkları. Son iki sütunda insan eksi kaynak farkı ve eşleştirilmiş aralığı yer alır.",""]
    rev=indexed(d["review"],"model","role","kind","metric","reference")
    rows=[]
    for r in d["reference_difference"]:
        if r["role"]=="main" and r["metric"]=="macro_f1":
            b,h=[rev[r["model"],"main","all","macro_f1",k] for k in ("source","human")]
            rows.append([NAMES[r["model"]],effect(b),ci(b),effect(h),ci(h),effect(r),ci(r)])
    tab(lines,["Model","Kaynak","%95 aralık","İnsan","%95 aralık","Fark","%95 aralık"],rows)
    lines+=["43 nadir hata çiftinde insan uzlaşısında nötr sınıf yoktu. Bu çiftler için insan etiketlerine göre doğruluk verildi.",""]
    tab(lines,["Model","B (%)","C (%)","Fark (yüzde puan)","%95 aralık"],
        [[NAMES[r["model"]],pt(r["B"]),pt(r["C"]),effect(r),ci(r)] for r in d["review"]
         if r["role"]=="diagnostic" and r["kind"]=="all" and r["reference"]=="human"])
    lines+=["## 7. Dokuz sistemin ortak alt örneklemi","",
            "300 grup için model içi kayıp aralığı ile BERTurk A'ya göre gürültülü puan farkının aralığı ayrı hesaplandı. "
            "Sekiz karşılaştırmanın Holm ailesi, iki ana örneklemdeki ailelerden ayrıdır.",""]
    rows=[]
    shared_tests={r["contrast"].removesuffix("-berturk"):r for r in d["shared_tests"]}
    for r in sorted((r for r in d["performance"] if r["split"]=="shared"),key=lambda r:-float(r["score"])):
        test=shared_tests.get(r["model"])
        rows.append([NAMES[r["model"]],pt(r["score"]),effect(r,"loss_"),ci(r,"loss_")]+(
            [effect(test),ci(test),fmt(test["p"],4),fmt(test["p_holm"],4)] if test else ["—"]*4))
    tab(lines,["Sistem","Gürültülü","Kayıp","%95 aralık","BERTurk'a fark","%95 aralık","p","Holm p"],rows)
    lines+=["[Koşullara göre dokuz sistem](dorduncu_asama_tum.md) · [İki değerlendiricinin kararları](dis_denetim_v2.md) · [Veri sözlüğü](besinci_asama_kontrol.md)",""]
    return "\n".join(lines)


def publish(data):
    products = {APPENDIX:appendix(data)}
    products.update({IMAGES/(name+".svg"):fn(data) for name,fn in FIGURES.items()})
    for file,body in products.items():
        write_atomic(file,lambda stream:stream.write(body))
    write_json(REPORT/"figures_and_tables.json",{f.as_posix():sha256(f) for f in products})
    print("Generated",APPENDIX,"and",len(FIGURES),"figures")


if __name__=="__main__":
    publish(load_results())
