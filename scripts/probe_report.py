"""Create a text-free, aggregate report. Strictly compare like-for-like seeds."""
import argparse
import csv
import json
from pathlib import Path
from statistics import mean

from robustness import tweet
from robustness.common import read_rows, sha256, verify_files, write_atomic
from robustness.noise import KINDS
from robustness.transfer import check_bundle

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


def input_audit(data, bundle, tokenizer_dir):
    """Check the actual post-truncation inputs without opening the final split."""
    from tokenizers import Tokenizer
    verify_files(data, "train.jsonl", "validation_clean.jsonl", "validation.jsonl")
    check_bundle(data, bundle)
    tweet.verify_base(tokenizer_dir)
    tok = Tokenizer.from_file(str(tokenizer_dir / "tokenizer.json"))
    tok.no_truncation()
    tok.no_padding()
    result, train = [], set()
    for name, file in (("Özgün eğitim", data / "train.jsonl"),
                       ("Özgün doğrulama", data / "validation_clean.jsonl"),
                       ("Özgün dahil 13 koşul", data / "validation.jsonl"),
                       ("Dış pilot, ham", bundle / "external.jsonl")):
        texts = tweet.model_inputs([r["text"] for r in read_rows(file)], tweet.NAME)
        ids = [tok.encode(t).ids for t in texts]
        inputs = [tuple(x[:tweet.MAX_LENGTH - 1] + x[-1:]) if len(x) > tweet.MAX_LENGTH
                  else tuple(x) for x in ids]
        collisions = sum(x in train for x in inputs) if train else "–"
        result.append([name, len(ids), max(map(len, ids)),
                       sum(len(x) > tweet.MAX_LENGTH for x in ids), collisions])
        if not train:
            train.update(inputs)
    return result


def build(probes, base, new, dest, review=None):
    audit = json.loads((probes / "audit.json").read_text(encoding="utf-8"))
    if audit["split"] != "validation" or audit["features"] != sha256(probes/"features.json"):
        raise ValueError("Different feature run")
    meta = json.loads((probes / "features.json").read_text(encoding="utf-8"))
    scores = [r for r in read(probes / "robust_scores.csv") if r["panel"] == "all"]
    details = read(probes / "subgroups.csv")
    contrasts = [r for r in read(probes / "robust_contrasts.csv") if r["panel"] == "all"]
    tokens = read(probes / "tokenization.csv")
    corrections = read(probes / "restoration.csv")
    lookup = {(r["model"], r["arm"], r["seed"]): r for r in scores}
    seed = "42"
    metrics = {}
    for m in NAMES:
        root = new if m == tweet.NAME else base
        prefix = root/"scores"/f"{m}-{seed}"
        source = json.loads((prefix/"A.meta.json").read_text(encoding="utf-8"))
        if (source["split"] != "validation" or source["bundle"] != meta["bundle"] or
                source["predictions_sha256"] != audit["predictions"][f"{m}-{seed}-A"] or
                source["predictions_sha256"] != sha256(prefix/"A.jsonl")):
            raise ValueError("Different A run")
        metrics[m] = {r["panel"]: r for r in read(prefix/"A.csv")}
    lines = ["# Yazım hataları karşısında karar ne kadar tutarlı?", "",
             "[Deney tasarımı ve kaynaklar](yeni_denemeler.md) · FSMTSAD grouped-v2 doğrulaması ve dış pilot", "",
             f"Denetlenen {len(audit['predictions'])} tahmin dosyasından hesaplandı. "
             "Bütün puanlar 0-100 ölçeğindedir. Nihai test puanı yoktur.", "",
             "## Aynı tohumla model karşılaştırması", "",
             "Her satırda ek gürültü uygulanmadan eğitilmiş model (A) ve tohum 42 kullanıldı. "
             "İlk üç puan macro-F1’dir. On iki koşulun her biri eşit ağırlıklıdır. Dış pilotta kaynak etiketleri korundu. "
             "Son iki sütun aynı konuma müdahale edilen alt kümedeki doğruluk oranlarıdır.", ""]
    summary = []
    for m, label in NAMES.items():
        v, r = metrics[m], lookup[m, "A", seed]
        grid = [float(a["f1"]) for k, a in v.items() if k.startswith("grid/")]
        if len(grid) != 12:
            raise ValueError("Expected 12 corruption cells")
        summary.append([label, percent(float(v["original"]["f1"])), percent(mean(grid)),
                        percent(float(v["external/provisional"]["f1"])),
                        percent(float(r["original_accuracy"])), percent(float(r["all_correct"]))])
    table(lines, ["Model", "Özgün", "12 koşul", "Dış pilot", "Eşlenmiş özgün", "Beşinde doğru"], summary)
    lines += [f"Özgün doğrulama {metrics['berturk']['original']['n']} metin, dış pilot "
              f"{metrics['berturk']['external/provisional']['n']} yorum içerir. Tek tohumdan elde edilen farklar "
              "diğer başlangıçlarda değişebilir. Farklı ön eğitim derlemleri, küçük harf işlemi ve "
              "belirteçleyiciler birlikte değiştiği için tek bir etkeni ayıramıyoruz.", ""]
    if review:
        lines += ["### İki değerlendiricinin uzlaştığı dış yorumlar", "",
                  "Her satırda aynı 234 yorum ve aynı tahminler iki farklı referansla puanlandı. "
                  "Sadece 11 yorum nötr etiketinde kaldığı için bu alt küme sınıf dengesine duyarlıdır. "
                  "Puanlar A kolu ve tohum 42 için macro-F1 değerleridir. [Denetim yöntemi](dis_denetim.md)", ""]
        table(lines, ["Model", "Ham / kaynak", "Ham / uzlaşı", "Düzeltilmiş / kaynak", "Düzeltilmiş / uzlaşı"],
              review_scores(review, base, new))
    lines += ["## Aynı konumda dört hata", "",
              f"{meta['n']} metin ve {meta['groups']} grup kullanıldı. Beşinde doğru sütununa girebilmek için "
              "hem özgün metni hem dört bozulmuş sürümü doğru sınıflandırmak gerekir. En az bir değişim, modelin "
              "ilk kararı yanlış olsa da sayılır. Kayıp, başlangıçta doğru sınıflandırılanların içinde en az bir kez "
              "yanlışa dönenlerin oranıdır. Tohumlar eşit ağırlıklıdır.", ""]
    body = []
    for m, label in NAMES.items():
        for arm in ("A", "D", "guard", "G", "B", "C", "E"):
            rows = [r for r in scores if r["model"] == m and r["arm"] == arm]
            if rows:
                body.append([label + " " + arm, ", ".join(sorted(r["seed"] for r in rows))] +
                            [percent(mean(float(r[k]) for r in rows)) for k in
                             ("original_accuracy", "mean_variant_accuracy", "all_correct", "any_flip", "loss_given_correct")])
    table(lines, ["Model ve kol", "Tohum", "Özgün", "Dört hata ort.", "Beşinde doğru",
                  "En az bir değişim", "Kayıp"], body)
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
        rows = [r for r in details if r["model"] == m and r["arm"] == "A" and r["seed"] == seed
                and r["kind"] == k and r["category"] == cat]
        if not rows:
            return "–"
        r, = rows
        return f"{r['flips']} / {r['n']}"

    encoders = [m for m in NAMES if m != "char-svm"]
    table(lines, ["Hata ve yeni biçim", "BERTurk", "ELECTRA", "TurkishBERTweet"],
          [[LABEL[k] + " · " + label] + [cell(m, k, cat) for m in encoders]
           for k in KINDS for cat, label in (("recognized", "tanındı"), ("unrecognized", "tanınmadı"))])
    lines += ["Hücreler, tohum 42 ve A kolu için tahmini değişen metin sayısını ve paydayı gösterir. "
              "Küçük gruplarda birkaç örnek sonucu değiştirebilir.", "",
              "## Parçalanma ile tahmin değişimi", "",
              f"Üç encoder’ın da hiçbir sürümü kesmediği ortak metin sayısı {meta['untruncated']}. "
              "Parça sayısının değişimi tüm cümle üzerinden ölçüldü. Birinci sayı sütununda metin değişse de modele "
              "birebir aynı girdi kimliklerini veren çiftler sayıldı. Bu çiftler kalan üç sütuna alınmadı. "
              "Hücreler, A kolu ve tohum 42 için tahmini değişen metin sayısını ve paydayı gösterir.", ""]
    table(lines, ["Model ve hata", "Aynı girdi", "Parça arttı", "Sayı aynı", "Parça azaldı"],
          [[NAMES[r["model"]]+" · "+LABEL[r["kind"]], r["unseen_edit"]] +
           [cell(r["model"], r["kind"], cat) for cat in ("longer", "same", "shorter")] for r in tokens])
    lines += ["Bunlar gözlemsel alt gruplardır. Sözcük sıklığı, konum ve hata türü de değişebileceğinden "
              "parçalanmanın nedensel etkisi olarak yorumlanamaz.", "",
              "## TurkishBERTweet girdi denetimi", "",
              "En uzun dizi kesilmeden önce, eşleşmeler ise küçük harf dönüşümü ve 128 token sınırından sonra "
              "ölçülür. Eşleşme, eğitimdeki bir girdiyle tamamen aynı olan token dizisini ifade eder. "
              "Kontrol aynı metnin farklı yazımlarını veya ön eğitimde görülmüş olmasını dışlamaz.", ""]
    table(lines, ["Küme", "Satır", "En uzun dizi", "Kesilen", "Eğitimle eşleşme"],
          input_audit(Path("data/fsmtsad_v2"), Path("data/transfer_v2"), tweet.BASE))
    write_atomic(dest, lambda f: f.write("\n".join(lines)))
    print(dest, len(lookup), "runs")


def review_scores(review, base, new):
    from scripts.score_transfer import scores
    from robustness.common import LABELS
    import numpy as np
    decisions = [json.loads(s) for s in review.read_text(encoding="utf-8").splitlines()]
    panel = {r["row_id"]: LABELS.index(r["consensus"]) for r in decisions if r["status"] == "preserved"}
    if len(decisions) != 300 or list(panel.values()).count(1) != 11 or len(panel) != 234:
        raise ValueError("Different human review cohort")
    result = []
    for m, label in NAMES.items():
        root = new if m == tweet.NAME else base
        with (root / "scores" / f"{m}-42" / "A.jsonl").open(encoding="utf-8") as file:
            items = [r for s in file if '"external/provisional"' in s
                     for r in [json.loads(s)] if r["row_id"] in panel]
        if [r["row_id"] for r in items] != list(panel):
            raise ValueError("Mismatched external reviews")
        refs = [np.array([r["truth"] for r in items]), np.array(list(panel.values()))]
        result.append([label] + [percent(scores(y, np.array([r[k] for r in items]))[0])
                                 for k in ("pred", "base") for y in refs])
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--probes", type=Path, default=Path("results/validation_probes"))
    parser.add_argument("--base", type=Path, default=Path("results/six_v1"))
    parser.add_argument("--tweet", type=Path, default=Path("results/tweet_v1"))
    parser.add_argument("--output", type=Path, default=Path("docs/dogrulama_tablolari.md"))
    parser.add_argument("--review", type=Path, help="Optional local double/decisions.jsonl")
    args = parser.parse_args()
    build(args.probes, args.base, args.tweet, args.output, args.review)
