"""Render the aggregate, paired tables from a verified local or full comparison."""
from collections import defaultdict
from statistics import mean

from phase3.verify import table
from phase4.jev import ART, LOCK, PROJECT, TARGET
from phase4.status import load, require
from robustness.common import sha256, write_atomic
from scripts.seed_metrics import GRID


NAMES = {"berturk": "BERTurk", "electra": "ELECTRA", "turkishbertweet": "TurkishBERTweet",
         "char-svm": "Karakter SVM", "llama": "Llama 3.1 8B", "deepseek": "DeepSeek R1 8B",
         "bilge-gguf": "BİLGE 9B GGUF", "gpt-oss": "GPT-OSS 20B", "jev": "Jev 1.13"}
KINDS = dict(ascii="ASCII", delete="Silme", insert="Ekleme", repeat="Tekrar")


def number(value, signed=False):
    v = float(value)*100
    return (f"{v:+.2f}" if signed else f"{v:.2f}").replace(".", ",").replace("-", "−")


def p_value(value):
    return f"{float(value):.4f}".replace(".", ",")


def render(info, summary, pairs, conditions, runs):
    full = info["scope"] == "full"
    systems = [s for s in NAMES if s != "jev" or full]
    scores = {r["system"]: r for r in summary}
    paired = {r["contrast"].removesuffix("-berturk"): r for r in pairs}
    require(set(scores) == set(systems) and set(paired) == set(systems[1:]), "Unexpected system set")
    cells = {(r["system"], r["panel"]): r for r in conditions}
    seeds = defaultdict(list)
    for r in runs:
        seeds[r["system"],r["panel"]].append(r)
    lines = ["# FSMTSAD · " + ("Dokuz sistemin karşılaştırması" if full else "Sekiz yerel sistemin karşılaştırması"),
             "", "[Protokol ve çalıştırma](dorduncu_asama.md) · [Ana test](ucuncu_asama.md)", "",
             "Her duygu sınıfından 100 kaynak, toplam 300 bağımsız grup. Her kaynağın özgün metni ve "
             "12 yazım bozulması koşulu birlikte puanlandı. Basılı değerler yuvarlandı. "
             "Farklar yuvarlamadan önce hesaplandı.", ""]
    if not full:
        lines.extend(["**Jev bu tabloda yer almıyor.** Ücretsiz hizmet HTTP 429 döndürdü. "
                      "Erişim engeli kaydedildi. Dokuz sistemli sonuçlar ayrı bir dosyada tutulur.", ""])
    lines += ["## Özgün ve gürültülü girdiler", "",
              "Macro-F1 0–100 ölçeğindedir. Gürültülü sütunu 12 koşulun eşit ağırlıklı ortalamasıdır. "
              "Kayıp, özgün puandan gürültülü puanın çıkarılmasıyla hesaplanır. "
              "Etiket değişimi, özgün tahmininden farklı bir tahmin alan koşul satırlarının yüzdesidir.", "",
              "| Sistem | Tohum sayısı | Özgün | Gürültülü | Kayıp (puan) | Etiket değişimi (%) | Geçersiz satır |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for s in systems:
        row = scores[s]
        flips = mean(float(cells[s,g]["flips"]) for g in GRID)
        loss = float(row["clean"])-float(row["noisy"])
        lines.append(f'| {NAMES[s]} | {row["seeds"]} | {number(row["clean"])} | {number(row["noisy"])} '
                     f'| {number(loss,True)} | {number(flips)} | {row["invalid"]} |')
    lines += ["", "Her denetimli sistemin A kolunda 42, 43 ve 44 tohumlarının puanları ortalandı. "
              "Dil modelleri girdi başına bir kez puanlandı. Geçersiz yanıtlar hata sayıldı. "
              "Küçük bir kayıp, tek başına yüksek sınıflandırma başarısı göstermez.", "",
              "## BERTurk A ile eşleştirilmiş gürültülü puan farkları", "",
              "Fark, ilgili sistemin gürültülü puanından BERTurk A puanı çıkarılarak bulundu. "
              "Her tekrarda aynı kaynağın tüm koşulları ve tohumları birlikte tutuldu. "
              "10.000 grup bootstrap örneği ve 10.000 grup içi sistem değişimi kullanıldı. "
              "Aralıklar tekildir. İki yönlü p değerlerine sekiz planlı karşılaştırma için Holm düzeltmesi uygulandı."
              + ("" if full else " Jev için düzeltme hesabında p = 1 kullanıldı. Bu bir ölçüm sonucu değildir."),
              "", "| Sistem | Fark (puan) | %95 güven aralığı | Ham p | Holm p |", "|---|---:|---:|---:|---:|"]
    for s in systems[1:]:
        r = paired[s]
        lines.append(f'| {NAMES[s]} | {number(r["delta"],True)} | {number(r["low"],True)} ile '
                     f'{number(r["high"],True)} | {p_value(r["p"])} | {p_value(r["p_holm"])} |')
    lines += ["", "## Hata türü ve düzeyi", "",
              "Her hücre 300 kaynak üzerinden macro-F1 verir. Değişen sütunu özgün metinden gerçekten "
              "farklılaşan girdi sayısıdır. Her koşulda kalan girdiler de puanlamaya dahildir.", "",
              "| Koşul | Değişen | " + " | ".join(NAMES[s] for s in systems) + " |",
              "|---|" + "---:|"*(len(systems)+1)]
    changed = 0
    for g in GRID:
        kind, rate = g.split("/")[1].split("-")
        sizes = {int(row["changed"]) for s in systems for row in seeds[s,g]}
        require(len(sizes)==1, "Changed subsets differ")
        n = sizes.pop()
        changed += n
        scores_at_g = " | ".join(number(cells[s,g]["f1"]) for s in systems)
        lines.append(f"| {KINDS[kind]} %{int(rate)} | {n} | {scores_at_g} |")
    lines += ["", "## Yalnızca değişen metinler", "",
              f"3.600 gürültü koşulu satırının {changed:,} tanesinde metin değişti. ".replace(",", ".")
              + "Her koşulda yalnızca değişen metinler seçildi ve aynı kaynakların özgün puanlarıyla "
              "eşleştirildi. Aşağıdaki sütunlar 12 koşula eşit ağırlık verir. "
              "Alt kümeler koşullara göre değiştiğinden bu tablo betimseldir.", "",
              "| Sistem | Eşleşen özgün | Değişmiş | Kayıp (puan) | Etiket değişimi (%) |",
              "|---|---:|---:|---:|---:|"]
    for s in systems:
        base, noisy, flips = (mean(mean(float(r[k]) for r in seeds[s,g]) for g in GRID)
                              for k in ("changed_baseline","changed_f1","changed_flip"))
        lines.append(f"| {NAMES[s]} | {number(base)} | {number(noisy)} | {number(base-noisy,True)} "
                     f"| {number(flips)} |")
    lines += ["", "## Yanıt denetimi", "",
              "3.900 koşul satırı 2.280 farklı metin içeriyor. Tekrarlanan metinler aynı yanıtı kullanıyor. "
              "Son sütun, yerel sunucunun uzunluk sınırı nedeniyle durduğunu bildirdiği yanıtları sayıyor.", "",
              "| Dil modeli | Benzersiz yanıt | Geçersiz yanıt | En uzun girdi (token) | En uzun çıktı (token) | Sınırda duran |",
              "|---|---:|---:|---:|---:|---:|"]
    for r in info["selected"].values():
        stop = "—" if r["system"] == "jev" else r["stopped_at_limit"]
        lines.append(f'| {NAMES[r["system"]]} | {r["completed"]} | {r["invalid_distinct"]} | '
                     f'{r["max_prompt_tokens"]} | {r["max_output_tokens"]} | {stop} |')
    lines += ["", "Bulgular dengeli 300 grupluk alt örneklemle sınırlıdır. "
              "Ön eğitim, görev için ince ayar, ağırlık sıkıştırması ve çıktı arayüzleri sistemden sisteme değişir. "
              "Bu karşılaştırma, mimari ya da model boyutunun tek başına etkisini ölçmez.", ""]
    return "\n".join(lines)


def generate(base):
    info = load(base/"verified.json")
    folder = base/"test/shared"
    require(info["scope"] == base.name and base.name in ("local","full")
            and info["protocol_sha256"] == LOCK and info["benchmark_sha256"] == TARGET
            and sha256(folder/"comparison_audit.json") == info["audit_sha256"], "Wrong verification")
    tables = []
    for name in ("comparison.csv", "shared_tests.csv", "conditions.csv", "seed_diagnostics.csv"):
        require(sha256(folder/name) == info["reports"][name], "Changed report table")
        tables.append(table(folder/name))
    md = render(info, *tables)
    dest = PROJECT/"docs"/("dorduncu_asama_tum.md" if base.name=="full" else "dorduncu_asama_yerel.md")
    write_atomic(dest, lambda stream: stream.write(md))
    return dest


if __name__ == "__main__":
    for path in (ART/"local", ART/"full"):
        if (path/"verified.json").is_file():
            print(generate(path))
