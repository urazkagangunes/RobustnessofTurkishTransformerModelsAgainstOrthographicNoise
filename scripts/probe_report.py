"""Create a text-free, aggregate report. Strictly compare like-for-like seeds."""
import argparse
import csv
import json
from pathlib import Path
from statistics import mean, stdev

from robustness import tweet
from robustness.common import read_rows, sha256, verify_files, write_atomic, write_csv
from robustness.noise import KINDS
from robustness.transfer import check_bundle
from scripts.score_probes import ARMS, SEEDS
from scripts.seed_metrics import EXTERNAL, MATCHED, calculate, indexed_runs

NAMES = {"berturk": "BERTurk", "electra": "ELECTRA", "char-svm": "Karakter SVM",
         tweet.NAME: "TurkishBERTweet"}
LABEL = dict(ascii="Türkçe harf → ASCII", delete="Silme", insert="Ekleme", repeat="Tekrar")


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def percent(x, signed=False):
    if x is None:
        return "–"
    return (f"{100*x:+.2f}" if signed else f"{100*x:.2f}").replace(".", ",")


def table(lines, head, rows):
    lines += ["| " + " | ".join(head) + " |", "|---" + "|---:" * (len(head)-1) + "|"]
    lines.extend("| " + " | ".join(map(str, row)) + " |" for row in rows)
    lines.append("")


def input_audit(data, bundle, tokenizer_dir, runs):
    """Check post-truncation overlap for each distinct training set, without scoring test."""
    from tokenizers import Tokenizer
    from scripts.score_transfer import ARM
    verify_files(data, "train.jsonl", "validation_clean.jsonl", "validation.jsonl")
    check_bundle(data, bundle)
    tweet.verify_base(tokenizer_dir)
    tok = Tokenizer.from_file(str(tokenizer_dir / "tokenizer.json"))
    tok.no_truncation()
    tok.no_padding()

    def encode(path, field="text"):
        texts = tweet.model_inputs([r[field] for r in read_rows(path)], tweet.NAME)
        ids = [tok.encode(t).ids for t in texts]
        inputs = [tuple(x[:tweet.MAX_LENGTH - 1] + x[-1:]) if len(x) > tweet.MAX_LENGTH
                  else tuple(x) for x in ids]
        return inputs, [len(ids), max(map(len, ids)), sum(len(x) > tweet.MAX_LENGTH for x in ids)]

    sources = [("A", data / "train.jsonl")]
    sources += [(f"{arm} · {s}", bundle / f"{regime}-{s}.jsonl")
                for regime, arm in ARM.items() if arm != "A"
                for s in SEEDS if (tweet.NAME, arm, s) in runs]
    training, all_ids = [], set()
    for label, path in sources:
        ids, stats = encode(path)
        training.append([label, *stats])
        all_ids.update(ids)
    evaluation = []
    for name, file, field in (("Özgün doğrulama", data / "validation_clean.jsonl", "text"),
                              ("Özgün dahil 13 koşul", data / "validation.jsonl", "text"),
                              ("Dış pilot, ham", bundle / "external.jsonl", "text"),
                              ("Dış pilot, düzeltilmiş", bundle / "external.jsonl", "corrected")):
        ids, stats = encode(file, field)
        evaluation.append([name, *stats, sum(x in all_ids for x in ids)])
    return training, evaluation


def estimate(row, key):
    value = percent(row[key])
    sd = row[key + "_sd"]
    return value if sd is None else f"{value} ± {percent(sd)}"


def subgroup_cell(rows, seeds):
    if not rows:
        return "–"
    if (len(rows) != len(seeds) or {int(r["seed"]) for r in rows} != set(seeds)
            or len({r["n"] for r in rows}) != 1):
        raise ValueError("Unpaired subgroup or inconsistent denominator")
    rates = [int(r["flips"]) / int(r["n"]) for r in rows]
    result = percent(mean(rates))
    if len(rates) > 1:
        result += " ± " + percent(stdev(rates))
    return f"{result} (n={rows[0]['n']})"


def build(probes, base, new, dest, review=None, seeds=SEEDS):
    audit = json.loads((probes / "audit.json").read_text(encoding="utf-8"))
    if audit["split"] != "validation" or audit["features"] != sha256(probes/"features.json"):
        raise ValueError("Different feature run")
    meta = json.loads((probes / "features.json").read_text(encoding="utf-8"))
    if meta["split"] != "validation" or meta["features"] != sha256(probes/"features.npz"):
        raise ValueError("Modified probe features")
    for name in ("robust_scores.csv", "subgroups.csv", "robust_contrasts.csv",
                 "tokenization.csv", "restoration.csv"):
        if audit.get("tables", {}).get(name) != sha256(probes / name):
            raise ValueError(f"Re-run scripts.score_probes to verify {name}")
    scores = [r for r in read(probes / "robust_scores.csv") if r["panel"] == "all"]
    details = read(probes / "subgroups.csv")
    contrasts = [r for r in read(probes / "robust_contrasts.csv") if r["panel"] == "all"]
    tokens = read(probes / "tokenization.csv")
    corrections = read(probes / "restoration.csv")
    runs = indexed_runs(scores, seeds, audit)
    if any(tuple(map(int, r["seeds"].split())) != tuple(sorted(seeds)) for r in contrasts):
        raise ValueError("Contrasts use different seeds")
    per_seed, metrics, counts = calculate(runs, audit, meta["bundle"], base, new, seeds, review)
    seed_label = ", ".join(map(str, sorted(seeds)))
    note = ("Hücrelerde tohum ortalaması ± örnek standart sapması gösterilir. "
            "Her tohum eşit ağırlıktadır. Standart sapma, eğitim tekrarları arasındaki değişimi ölçer."
            if len(seeds) > 1 else "Tek tohumlu pilot ölçümünde standart sapma hesaplanmadı.")
    lines = ["# Yazım hataları karşısında karar ne kadar tutarlı?", "",
             "[Deney tasarımı ve kaynaklar](yeni_denemeler.md) · FSMTSAD grouped-v2 doğrulaması ve dış pilot", "",
             f"{len(runs)} tahmin dosyası denetlendi. Eğitim tohumları {seed_label}. "
             f"Puanlar 0–100 ölçeğindedir. {note} Nihai test puanlanmadı.", "",
             "## Özgün eğitimle model karşılaştırması", "",
             "A kolu ek yazım hatası olmadan eğitildi. İlk üç sütunda macro-F1 verilir. "
             "Her tohumda önce 12 gürültü koşulunun aritmetik ortalaması hesaplandı. "
             "Son iki sütun aynı konuma müdahale edilen alt kümedeki doğruluk oranlarıdır.", ""]
    table(lines, ["Model", "Özgün", "12 koşul", "Dış pilot", "Eşlenmiş özgün", "Beşinde doğru"],
          [[label] + [estimate(metrics[m, "A"], k) for k in
                      ("clean_f1", "grid_f1", "external_f1", "original_accuracy", "all_correct")]
           for m, label in NAMES.items()])
    lines += [f"Özgün doğrulama {counts['original']} metin, dış pilot {counts[EXTERNAL]} yorum içerir. "
              "Karakter SVM’nin özgün eğitiminde tohum değişimi sonuçları değiştirmez. "
              "Ön eğitim verileri, küçük harf işlemi ve belirteçleyiciler birlikte değiştiği için "
              "puan farkları tek bir etkene bağlanamaz.", "",
              "## Eğitim ve düzeltme stratejileri", "",
              "A özgün eğitim, B rastgele hata, C derlemde gözlenen sıklıklara göre hata, E ise ASCII "
              "dönüşümü dışarıda bırakılan eğitimdir. D standart düzeltme, guard biçimbilimsel koruma, "
              "G ise korumalı düzeltme ile özgün kararın birleşimidir. Bu üç yöntem A ağırlıklarını kullanır. "
              "Kayıp, her tohumun özgün macro-F1 değerinden 12 koşul ortalamasının çıkarılmasıyla hesaplandı.", ""]
    order = [(m, a) for m in NAMES for a in ARMS if (m, a) in metrics]
    table(lines, ["Model ve kol", "Özgün", "12 koşul", "Kayıp (puan)", "Dış ham", "Dış düzeltilmiş"],
          [[f"{NAMES[m]} {a}"] + [estimate(metrics[m, a], k) for k in
            ("clean_f1", "grid_f1", "drop", "external_f1", "corrected_f1")] for m, a in order])
    if review:
        lines += ["### İki değerlendiricinin uzlaştığı dış yorumlar", "",
                  "A kolunun aynı 234 yoruma ait tahminleri iki farklı referansla puanlandı. "
                  "Yalnız 11 yorumda nötr uzlaşısı olduğu için bu ikincil karşılaştırma sınıf dengesine duyarlıdır. "
                  "[Denetim yöntemi](dis_denetim.md)", ""]
        table(lines, ["Model", "Ham / kaynak", "Ham / uzlaşı", "Düzeltilmiş / kaynak", "Düzeltilmiş / uzlaşı"],
              [[label] + [estimate(metrics[m, "A"], f"review_{side}_{ref}")
                          for side in ("raw", "corrected") for ref in ("source", "consensus")]
               for m, label in NAMES.items()])
    lines += ["## Aynı konumda dört hata", "",
              f"{meta['n']} metin ve {meta['groups']} grup kullanıldı. Beşinde doğru sütununa girebilmek için "
              "hem özgün metni hem dört bozulmuş sürümü doğru sınıflandırmak gerekir. En az bir değişim, modelin "
              "ilk kararı yanlış olsa da sayılır. Kayıp, başlangıçta doğru sınıflandırılanların içinde en az bir kez "
              "yanlışa dönenlerin oranıdır.", ""]
    table(lines, ["Model ve kol", "Özgün", "Dört hata ort.", "Beşinde doğru", "En az bir değişim", "Kayıp"],
          [[f"{NAMES[m]} {a}"] + [estimate(metrics[m, a], k) for k in MATCHED] for m, a in order])
    lines += ["### Beşinde doğru oranının eşleştirilmiş farkları", "",
              "İlk model veya kolun oranından ikincinin oranı çıkarıldı. Ortak tohumlardaki farklar aynı metinde "
              "ortalandı. %95 aralıklar 10.000 grup bootstrap çekilişinden gelir. Aralıklar yalnızca örneklem "
              "belirsizliğini yansıtır. Çoklu karşılaştırma düzeltmesi yapılmadı.", ""]
    table(lines, ["Karşılaştırma", "Tohumlar", "Fark (puan)", "Alt", "Üst"],
          [[r["left"]+" − "+r["right"], r["seeds"]] +
           [percent(float(r[k]), True) for k in ("delta", "ci_low", "ci_high")] for r in contrasts])
    lines += ["## Düzeltici kaynak sözcüğü geri getirebiliyor mu?", "",
              "Her hata türünde aynı sayıdaki hedef sözcük bozuldu. Doğru müdahalede sözcük birebir kaynak biçimine döner. "
              "Kesinlik yalnızca müdahaleler, geri kazanım ise tüm hedefler üzerinden hesaplanır. Son sütun tüm "
              "cümlenin kaynak metinle birebir örtüştüğü örneklerin sayısıdır.", ""]
    table(lines, ["Kol ve hata", "Müdahale", "Doğru", "Yanlış", "Kesinlik", "Geri kazanım", "Tam cümle"],
          [[r["arm"]+" · "+LABEL[r["kind"]], r["attempts"], r["recovered"], r["wrong_change"],
            percent(float(r["precision"])) if r["precision"] else "–", percent(float(r["recovery"])),
            r["sentence_recovered"]] for r in corrections])
    for a in ("D", "guard"):
        rows = [r for r in corrections if r["arm"] == a]
        n, tried, fixed = [sum(int(r[k]) for r in rows) for k in ("n", "attempts", "recovered")]
        lines += [f"- **{a}** toplam {n} hedefin {fixed} tanesini geri getirdi (%{percent(fixed/n)}). "
                  f"{tried} müdahalenin {tried-fixed} tanesi farklı bir sözcük üretti. Ek hata uygulanmamış "
                  f"{meta['n']} metnin {rows[0]['clean_sentence_changes']} tanesinde değişiklik yaptı."]
    lines += ["", "Kaynakta da doğal yazım hataları bulunabilir. Özgün metne yapılan her müdahaleyi yanlış saymadık.", "",
              "## Biçimbilim çözümleyicisinin tanıdığı biçimler", "",
              f"Çözümleyici {meta['morphology']['types']} farklı yazımın {meta['morphology']['recognized']} tanesini "
              "tanıdı. Aşağıdaki tabloda kaynak sözcüğü tanınmayan örnekler dışarıda tutuldu. "
              "Bir çözümleme bulunması, sözcüğün bağlamda doğru ya da duygu etiketinin korunmuş olduğunu kanıtlamaz.", ""]

    def cell(m, k, cat):
        rows = [r for r in details if r["model"] == m and r["arm"] == "A"
                and r["kind"] == k and r["category"] == cat]
        return subgroup_cell(rows, seeds)

    encoders = [m for m in NAMES if m != "char-svm"]
    table(lines, ["Hata ve yeni biçim", "BERTurk", "ELECTRA", "TurkishBERTweet"],
          [[LABEL[k] + " · " + label] + [cell(m, k, cat) for m in encoders]
           for k in KINDS for cat, label in (("recognized", "tanındı"), ("unrecognized", "tanınmadı"))])
    lines += ["Hücrelerde A kolunun tahmin değiştirme yüzdesi ve her tohumda kullanılan metin sayısı yer alır. "
              "Küçük gruplarda birkaç örnek sonucu değiştirebilir.", "",
              "## Parçalanma ile tahmin değişimi", "",
              f"Üç encoder’ın da hiçbir sürümü kesmediği ortak metin sayısı {meta['untruncated']}. "
              "Parça sayısının değişimi tüm cümle üzerinden ölçüldü. Aynı girdi sütunu, metin değişse de modele "
              "birebir aynı girdi kimliklerini veren çiftlerin sayısıdır. Bu çiftler kalan üç sütuna alınmadı. "
              "Son üç sütunda A kolunun tahmin değiştirme yüzdesi ve tohum başına metin sayısı verilir.", ""]
    table(lines, ["Model ve hata", "Aynı girdi", "Parça arttı", "Sayı aynı", "Parça azaldı"],
          [[NAMES[r["model"]]+" · "+LABEL[r["kind"]], r["unseen_edit"]] +
           [cell(r["model"], r["kind"], cat) for cat in ("longer", "same", "shorter")] for r in tokens])
    lines += ["Bunlar gözlemsel alt gruplardır. Sözcük sıklığı, konum ve hata türü de değişebileceğinden "
              "parçalanmanın nedensel etkisi olarak yorumlanamaz.", "",
              "## TurkishBERTweet girdi denetimi", "",
              "En uzun dizi kesilmeden önce ölçüldü. A kolunda eğitim metinleri tüm tohumlarda aynıdır. "
              "Diğer kollarda her tohum için üretilen girdiler ayrı incelendi.", ""]
    training, evaluation = input_audit(Path("data/fsmtsad_v2"), Path("data/transfer_v2"), tweet.BASE, runs)
    table(lines, ["Eğitim kolu", "Satır", "En uzun dizi", "Kesilen"], training)
    lines += ["Eşleşme, herhangi bir eğitim girdisiyle Türkçe küçük harf dönüşümü ve 128 token sınırından sonra "
              "aynı token dizisine sahip satır sayısıdır. Bu kontrol ön eğitim verileriyle örtüşmeyi dışlamaz.", ""]
    table(lines, ["Küme", "Satır", "En uzun dizi", "Kesilen", "Eğitimle eşleşme"], evaluation)
    lines += ["## Tohumlara göre TurkishBERTweet sonuçları", "",
              "İlk üç ölçüt macro-F1, son ölçüt eşleştirilmiş beş sürümde birlikte doğruluk yüzdesidir.", ""]
    table(lines, ["Kol", "Tohum", "Özgün", "12 koşul", "Dış ham", "Beşinde doğru"],
          [[r["arm"], r["seed"]] + [percent(r[k]) for k in
           ("clean_f1", "grid_f1", "external_f1", "all_correct")]
           for r in per_seed if r["model"] == tweet.NAME])
    aggregate = [dict(model=m, arm=a, seeds=seed_label, **metrics[m, a]) for m, a in order]
    write_csv(probes/"model_by_seed.csv", list(per_seed[0]), per_seed)
    write_csv(probes/"model_summary.csv", list(aggregate[0]), aggregate)
    write_atomic(dest, lambda f: f.write("\n".join(lines)))
    print(dest, len(runs), "prediction files,", len(metrics), "model/arm combinations")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--probes", type=Path, default=Path("results/validation_probes"))
    parser.add_argument("--base", type=Path, default=Path("results/six_v1"))
    parser.add_argument("--tweet", type=Path, default=Path("results/tweet_v1"))
    parser.add_argument("--output", type=Path, default=Path("docs/dogrulama_tablolari.md"))
    parser.add_argument("--review", type=Path, help="Optional local double/decisions.jsonl")
    parser.add_argument("--seeds", nargs="+", type=int, choices=SEEDS, default=SEEDS)
    args = parser.parse_args()
    build(args.probes, args.base, args.tweet, args.output, args.review, args.seeds)
