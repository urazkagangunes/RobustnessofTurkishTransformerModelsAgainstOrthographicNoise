"""Probe Jev Free with synthetic text, without loading research data."""
import argparse
import os
from contextlib import closing
from pathlib import Path

from robustness.common import JEV_FREE_MODEL, LABELS, write_json
from robustness.llm import JevPredictor, RequestFailure


# TurkishSentimentComparison/src/llm/jev_zero_shot_classifier.py, TRSAv1 pilot.
# This question is available only for the synthetic connectivity check.
PILOT_QUESTION = {
    "type": "choice",
    "instructions": "Türkçe kullanıcı yorumunun genel duygu yönü nedir?",
    "criteria": {
        "positive": "Genel olarak memnuniyet, övgü veya olumlu değerlendirme ifade eder.",
        "negative": "Genel olarak memnuniyetsizlik, eleştiri veya olumsuz değerlendirme ifade eder.",
        "neutral": "Genel olarak belirgin bir olumlu veya olumsuz değerlendirme içermez ya da iki yön birbirini dengeler.",
    },
}


def explain(error, authentication):
    if error.winerror == 10013:
        if os.environ.get("CODEX_SANDBOX_NETWORK_DISABLED") == "1":
            return ("Bu Codex oturumunda dış ağ erişimi kapalı (WinError 10013). "
                    "Jev'e istek ulaşmadı. Proje klasöründeki Jev_Kontrol.cmd dosyasını "
                    "Windows Dosya Gezgini'nde açarak bağlantıyı sınayabilirsin.")
        return ("Windows bu işlem için ağ bağlantısına izin vermedi (WinError 10013). "
                "Python'un dış ağ izinlerini veya kurum ağ politikasını kontrol et.")
    code = error.http_status
    if code is None:
        return f"OpenCode bağlantısı kurulamadı. {error}"
    if code in (401, 403):
        if authentication == "anonymous":
            return (f"HTTP {code}. Anahtarsız istek reddedildi. Bu kod tek başına nedeni göstermiyor. "
                    "Varsa OpenCode Console anahtarını OPENCODE_API_KEY olarak tanımlayıp tekrar deneyebilirsin.")
        return f"HTTP {code}. Anahtarlı istek reddedildi. Console anahtarını ve hesap erişimini kontrol et."
    if code in (402, 404):
        return f"HTTP {code}. Ücretsiz model veya uç nokta erişimini OpenCode üzerinden kontrol et."
    if code in (429, 529):
        return f"HTTP {code}. İstek sınırı veya yoğunluk nedeniyle daha sonra tekrar dene."
    return f"HTTP {code}. Sunucu başarılı bir karar döndürmedi."


def probe(reference=False):
    metadata = dict(provider="opencode", model=JEV_FREE_MODEL)
    text = "Deneme ürünü beklentilerimi karşıladı, çok memnunum."
    with closing(JevPredictor(metadata, PILOT_QUESTION if reference else None)) as predict:
        result = dict(provider=metadata["provider"], model=metadata["model"], ok=False,
                      question="trsav1_pilot" if reference else "orthography",
                      authentication=metadata["authentication"], transport=metadata["transport"])
        try:
            label, raw = predict(text)
        except RequestFailure as error:
            return dict(result, http_status=error.http_status, winerror=error.winerror,
                        message=explain(error, metadata["authentication"]))
        except (RuntimeError, ValueError, OSError) as error:
            return dict(result, message=str(error))
    if label not in LABELS:
        return dict(result, message="Geçerli bir duygu etiketi alınamadı.")
    usage = raw["usage"]
    return dict(result, ok=True, model=raw["model"], prediction=label,
                cost=usage["cost"], billing_source=usage["opencode"]["billing_source"])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reference", action="store_true", help="Use the TurkishSentimentComparison pilot question")
    cli.add_argument("--output", type=Path, help="Optional diagnostic JSON file")
    args = cli.parse_args()
    result = probe(args.reference)
    print(f"{result['transport']} | {result['question']} | {result['authentication']}")
    if args.output:
        write_json(args.output, result)
    if not result["ok"]:
        raise SystemExit(f"Jev kontrolü tamamlanamadı. {result['message']}")
    print(f"Jev bağlantısı başarılı. Model {result['model']}, tahmin {result['prediction']}.")
    print(f"Ücretsiz kullanım doğrulandı. billing_source={result['billing_source']}, cost={result['cost']}")


if __name__ == "__main__":
    main()
