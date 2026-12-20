"""Probe Jev Free with synthetic text, without loading research data."""
import argparse
import os
from pathlib import Path
from types import SimpleNamespace

from robustness.common import LABELS, write_json
from robustness.llm import RequestFailure, setup


def explain(error, authentication):
    if error.winerror == 10013:
        if os.environ.get("CODEX_SANDBOX_NETWORK_DISABLED") == "1":
            return ("Bu Codex oturumunda dış ağ erişimi kapalı (WinError 10013). "
                    "Jev'e istek ulaşmadı. Proje klasöründeki Jev_Kontrol.cmd dosyasını "
                    "Windows Dosya Gezgini'nde açarak bağlantıyı sınayabilirsin.")
        return ("Windows bu işlem için ağ bağlantısına izin vermedi (WinError 10013). "
                "Python'un dış ağ izinlerini veya kurum ağ politikasını kontrol et.")
    code = error.http_status
    if code in (401, 403):
        if authentication == "anonymous":
            return (f"HTTP {code}. OpenCode anahtarsız isteği reddetti. "
                    "Ücretsiz model için OpenCode Console anahtarını OPENCODE_API_KEY olarak tanımlayabilirsin.")
        return f"HTTP {code}. OpenCode bu anahtara erişim vermedi. Console anahtarını ve hesap erişimini kontrol et."
    if code in (402, 404):
        return f"HTTP {code}. Ücretsiz model veya uç nokta erişimini OpenCode üzerinden kontrol et."
    if code in (429, 529):
        return f"HTTP {code}. İstek sınırı veya yoğunluk nedeniyle daha sonra tekrar dene."
    return f"HTTP {code}. Sunucu başarılı bir karar döndürmedi."


def probe():
    args = SimpleNamespace(system="jev", model=None, split="validation", seed=42)
    metadata, predict = setup(args, "synthetic-check")
    result = dict(provider=metadata["provider"], model=metadata["model"], ok=False)
    text = "Deneme ürünü beklentilerimi karşıladı, çok memnunum."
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
    cli.add_argument("--output", type=Path, help="Optional diagnostic JSON file")
    args = cli.parse_args()
    result = probe()
    if args.output:
        write_json(args.output, result)
    if not result["ok"]:
        raise SystemExit(f"Jev kontrolü tamamlanamadı. {result['message']}")
    print(f"Jev bağlantısı başarılı. Model {result['model']}, tahmin {result['prediction']}.")
    print(f"Ücretsiz kullanım doğrulandı. billing_source={result['billing_source']}, cost={result['cost']}")


if __name__ == "__main__":
    main()
