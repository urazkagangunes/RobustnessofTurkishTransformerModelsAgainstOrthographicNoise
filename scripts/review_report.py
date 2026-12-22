"""Rebuild the dated two-page supplement from the completed external human review."""
import argparse
import json
from pathlib import Path

from robustness.common import sha256
from scripts.transfer_report import (BLUE, D, E, EXT, JADE, M, MINT, MUTED, NAMES,
                                     PALE, Report, num, read_table)

# The commentary refers to these two submissions. New panels need a new interpretation.
SUBMISSIONS = {
    "A": "ca23edfe9109ede73ef36fc002e43f7e2dc67924c3c6367bf80a660ddf1bc0a6",
    "B": "f891fbb3f0bb6f2bbf79cd76f7f14343f6ad72c639ee3ec7a81e4c0ee01abca0",
}


class Supplement(Report):
    date = "22 ARALIK 2026"
    page_count = 2
    footer = "Uraz Kağan Güneş   /   TRSAv1_fixed   •   Dış pilot ve insan denetimi"

    def build(self, root):
        folder = root / "double"
        stats = json.loads((folder / "agreement.json").read_text(encoding="utf-8"))
        profile = json.loads((folder / "review_profile.json").read_text(encoding="utf-8"))
        if (profile["answers_sha256"] != SUBMISSIONS or
                any(sha256(root / f"duygu_{k}_600.json") != v for k, v in SUBMISSIONS.items())):
            raise ValueError("This dated supplement requires the original A and B submissions.")
        scores = read_table(folder / "matched_scores.csv")
        contrasts = read_table(folder / "matched_contrasts.csv")
        if (len(scores) != 80 or len(contrasts) != 12 or
                any(r["seeds"] != "42 43 44" or r["n"] != "234" for r in scores + contrasts) or
                any(r["bootstrap"] != "10000" or r["groups"] != "234" for r in contrasts)):
            raise ValueError("Expected the complete 234-review sensitivity analysis.")
        v = {(r["model"], r["arm"], r["reference"]): r for r in scores if r["view"] == "raw"}
        differences = {(r["model"], r["reference"], r["view"]):
                       [100 * float(r[k]) for k in ("delta", "ci_low", "ci_high")] for r in contrasts}
        for m in E:
            for ref in ("source", "consensus"):
                delta = float(v[m, "C", ref]["macro_f1"]) - float(v[m, "B", ref]["macro_f1"])
                if abs(delta * 100 - differences[m, ref, "raw"][0]) > 1e-8:
                    raise ValueError("Scores and contrasts disagree")
        if not (differences["electra", "consensus", "raw"][2] < 0 and
                all(lo <= 0 <= hi for _, lo, hi in
                    [differences[m, "consensus", "raw_minus_corrected"] for m in E])):
            raise ValueError("Review the interpretation for these models.")
        self.cv.setTitle("Doğal yazım ve Türkçe duygu analizi | İki değerlendiricinin sonuçları")
        self.cv.setSubject("300 dış yorumda insan uyumu ve 234 yorumda etiket duyarlılığı")
        self.cv.setAuthor("Uraz Kağan Güneş")
        self.begin(1, "DIŞ PİLOT    /    İNSAN DENETİMİ", "İki kişi aynı duyguyu ne sıklıkla seçti?")
        self.body("Araştırmanın yazarı (A) ve ikinci bir değerlendirici (B), 300 kullanıcı yorumunun ham ve otomatik düzeltilmiş sürümlerini bağımsız olarak etiketledi. Her biri 600 karar verdi. Formlar aynı yorumun iki sürümünü ayrı oturumlarda, sürüm bilgisi, kaynak etiketi ve model tahmini olmadan gösterdi.")
        ci = profile["intervals"]
        pct = lambda x: ("%g" % round(100*x, 1)).replace(".", ",")
        dec = lambda x: f"{x:.3f}".replace(".", ",")
        cards = [
            ("SÜRÜMLERDE UYUM", "%"+pct(stats["agreement"]), "492 / 600 aynı karar"),
            ("COHEN KAPPA", dec(stats["kappa"]), "%95 aralık    " + " - ".join(map(dec, ci["kappa_ci"]))),
            ("TAM UZLAŞI", str(stats["counts"]["preserved"])+" / 300", "Dört karar aynı    •    %78"),
        ]
        w = (D - 14)/3
        for i, (caption, value, detail) in enumerate(cards):
            x = M+i*(w+7)
            self.box(x, self.y, w, 72, MINT if i == 0 else PALE)
            self.text(x+10, self.y+16, caption, 8.5, "B", JADE)
            self.text(x+10, self.y+42, value, 19, "B", BLUE)
            self.text(x+10, self.y+60, detail, 9, "Body", MUTED)
        self.y += 86
        self.title("En çok nötr sınıfında ayrıştılar")
        self.body("108 farklı kararın 99’unda bir kişi nötr seçti. A, 121 metni nötr buldu. B, 28 metni nötr buldu. İkisinin de nötr dediği 25 metin vardı. Bu ayrışma, tek başına hangi değerlendiricinin haklı olduğunu göstermez.")
        names = ["Olumsuz", "Nötr", "Olumlu", "Belirsiz"]
        self.table(["A / B", *names, "Toplam"],
                   [[label, *map(str, row), str(sum(row))] for label, row in zip(names, profile["confusion"])] +
                   [["Toplam", *[str(sum(c)) for c in zip(*profile["confusion"])], "600"]],
                   [22, 17, 14, 16, 16, 15], (2,), 21)
        self.body("Satırlar A’nın, sütunlar B’nin kararlarını gösterir. Uyum ham metinlerde 243/300, düzeltilmiş metinlerde 249/300 oldu. Belirsiz seçeneği, uyum ve ağırlıksız kappa hesabında dördüncü kategori olarak yer aldı.", True)
        self.title("Hangi yorumlar yeniden puanlandı?")
        self.table(["Çift düzeyinde karar", "Yorum", "Pay"],
                   [[text, str(stats["counts"].get(key, 0)), "%" + pct(stats["counts"].get(key, 0)/300)]
                    for key, text in (("preserved", "Dört karar aynı kesin etikette birleşti"),
                                      ("disagree", "En az bir sürümde iki kişi farklı kesin etiket verdi"),
                                      ("uncertain", "En az bir kişi belirsiz seçti"),
                                      ("changed", "İki kişi de iki sürüm arasında aynı duygu değişimini gördü"))],
                   [72, 14, 14], (1,), 21)
        self.body("A, 28 yorumda iki sürüme farklı karar verdi. Bunların 27’sinde sürümlerden biri nötrdü. B, her çiftte aynı kararı verdi. İki kişinin birlikte saptadığı değişim olmaması, bütün düzeltmelerin duyguyu koruduğunu kanıtlamaz.")
        self.body("Ek analize yalnızca tam uzlaşı sağlanan 234 yorumu aldık. Diğer 66 yorum da kaynak etiketleriyle ana dış pilotta kaldı. Denetimin amacı, metnin ifade ettiği duyguyu değerlendirmekti.")
        self.body("Belirsizlik varsa çift önce bu gruba ayrıldı. Uyum için %95 güven aralığı %78 ile %86 arasındadır. Her çekilişte iki sürüm aynı yorumla birlikte tutuldu. 300 yorum 10.000 kez yeniden örneklendi.", True)
        self.finish()

        self.begin(2, "ETİKET DUYARLILIĞI    /    MODEL SONUÇLARI", "Etiket seçimi karşılaştırmayı etkiliyor")
        self.body("234 yorumda iki kişinin dört kararı da aynıydı. Bu yorumların 178’inde ortak karar kaynak etiketiyle örtüştü. Kaynakta nötr olan 61 yorumun 30’u olumsuz, 21’i olumlu, 10’u nötr değerlendirildi.")
        self.title("Aynı 234 ham yorum ve aynı model tahminleri")
        self.body("B eğitimde rastgele hata ekledi. C aynı konumlarda hata türünü ayrı bir derlemde gözlenen sıklıklara göre seçti. Her iki yöntemi önce kaynak, sonra insan uzlaşı etiketleriyle puanladık.")
        self.table(["Eğitim", "Kaynak F1", "Uzlaşı F1", "Nötr F1 / kaynak", "Nötr F1 / uzlaşı"],
                   [[NAMES[m]+"   "+arm] + [num(float(v[m, arm, ref][metric]))
                     for metric in ("macro_f1", "neutral") for ref in ("source", "consensus")]
                    for m in E for arm in ("B", "C")], [25, 16, 15, 22, 22], (3,), 22)
        self.body("İlk iki puan üç sınıfın ortalaması olan macro-F1, son ikisi nötr sınıfı F1 değeridir. Puanlar 0-100 ölçeğinde üç eğitim tohumunun ortalamasıdır. Uzlaşı grubunda 109 olumsuz, 11 nötr ve 114 olumlu yorum var.", True)
        self.title("Sıklığa göre artırma ile rastgele artırma arasındaki fark")
        series = []
        for m in E:
            series.append(self.forestrow(NAMES[m]+"   /   300 kaynak", m, "C-B", EXT))
            for ref, label in (("source", "234 kaynak"), ("consensus", "234 uzlaşı")):
                series.append((NAMES[m]+"   /   "+label, differences[m, ref, "raw"]))
        self.forest(series)
        self.body("Nokta, ham metinde C eksi B macro-F1 farkını puan cinsinden gösterir. Sol taraf B lehinedir. Çizgiler 10.000 eşleştirilmiş bootstrap çekilişinin %95 aralığıdır. Her çekilişte aynı yorumlar ve üç ortak tohum kullanıldı.", True)
        self.title("Yazım hatasına dayanıklılık için ne söylenebilir?")
        self.body("ELECTRA’da insan etiketleriyle B, C’nin 2,90 puan önünde. Aynı yorumların düzeltilmiş sürümlerinde de B önde. Ham metindeki C eksi B farkından düzeltilmiş metindeki farkı çıkarınca sonuç -1,12 puan oluyor. %95 aralık -2,54 ile +0,23 arasında ve sıfırı içeriyor.")
        self.body("Bu nedenle ham puandaki farkı yalnızca yazım hatasına bağlayamıyoruz. Kaynak etiketli 300 yorum ana dış pilot olarak kaldı. Uzlaşı grubundaki 11 nötr örnek, sınıflara eşit ağırlık veren macro-F1’i tekil kararlara duyarlı kılıyor.", True)
        self.body("Kaynaklar    TRSAv1_fixed, iki bağımsız form ve 21 Aralık model tahminleri. Analiz keşifseldir. Çoklu karşılaştırma düzeltmesi yapılmadı. FSMTSAD nihai test kümesi bu çalışmaya dahil edilmedi.", True)
        self.finish()
        self.cv.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("results/six_v1"))
    parser.add_argument("--review", type=Path, default=Path("outputs/dis-denetim-v1"))
    parser.add_argument("--fonts", type=Path, default=Path("C:/Windows/Fonts"))
    args = parser.parse_args()
    dest = Path("output/pdf/dis_denetim_sonuclari.pdf")
    Supplement(args.root, dest, args.fonts, False).build(args.review)
    print(dest, sha256(dest))
