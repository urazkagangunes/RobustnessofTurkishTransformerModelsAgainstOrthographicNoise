"""Read the local queue, progress logs and committed metadata without loading models."""
from datetime import datetime, timedelta
from pathlib import Path
import json
import re
from statistics import median

from scripts.run_transfer import ARMS, ORIGINAL_ENCODERS


def progress(root):
    state=json.loads((root/"status.json").read_text(encoding="utf-8"))
    jobs=[f"{e}-{a}-{s}" for s in state.get("seeds", (42,43,44))
          for e in state.get("encoders", ORIGINAL_ENCODERS) for a in state.get("arms", ARMS)]
    trained=[j for j in jobs if (root/j/"metadata.json").exists()]
    done=0
    for j in trained:
        encoder,arm,seed=j.split("-")
        tags={"clean":["A","D","guard","G"],"random":["B"],"empirical":["C"],"noascii":["E"]}[arm]
        done+=int(all((root/"scores"/f"{encoder}-{seed}"/f"{t}.meta.json").exists() for t in tags))
    phase={"training":"Eğitim","validation and external pilot":"Doğrulama ve dış pilot",
           "waiting for current training":"Önceden başlatılan eğitim bekleniyor",
           "complete":"Kuyruk bitti","failed":"Hata","insufficient disk space":"Yetersiz disk"}.get(
               state["stage"],state["stage"])
    now=datetime.now()
    print("  TÜRKÇE DUYGU ANALİZİ    |    "+now.strftime("%d.%m.%Y %H.%M"))
    print("  "+"-"*60)
    print(f"  Eğitim     {len(trained):>2} / {len(jobs)}     Değerlendirme     {done:>2} / {len(jobs)}")
    print("  "+phase+"    "+state["system"])
    if done==len(jobs):
        return
    path=root/"logs"/(state["system"]+("-score" if state["stage"].startswith("val") else "")+".log")
    if state["stage"] == "waiting for current training" and not path.exists():
        path = root / "logs" / "pilot42.err"
    if path.exists():
        with path.open("rb") as f:
            f.seek(max(0,path.stat().st_size-16384))
            raw = f.read()
            text=raw.decode("utf-16-le" if b"\x00" in raw else "utf-8",errors="replace")
        values=re.findall(r"(\d+)/(\d+)\s*\[",text)
        values=[(int(a),int(b)) for a,b in values if int(b)>1000]
        if values:
            i,n=values[-1]
            print(f"  Adım       {i} / {n}     %{100*i/n:.1f}")
        age=now-datetime.fromtimestamp(path.stat().st_mtime)
        if age.total_seconds()>240:
            print("  Günlük dört dakikadır değişmedi. İşlem durumunu kontrol edin.")
            return
    durations=[]
    for j in trained:
        start=root/j/"training.json"
        if start.exists():
            seconds=(root/j/"metadata.json").stat().st_mtime-start.stat().st_mtime
            if seconds>0:
                durations.append(seconds)
    if durations and state["stage"] in ("training","validation and external pilot"):
        per_job=median(durations)+100
        elapsed=(now-datetime.fromisoformat(state["time"])).total_seconds()
        remaining=max(0,per_job*(len(jobs)-len(trained))+100*(len(trained)-done)-elapsed)
        estimate=now+timedelta(seconds=remaining)
        print("  Yaklaşık bitiş    "+estimate.strftime("%d.%m %H.%M")+"    (geçmiş sürelerden tahmin)")
    print("  Sonuçlar  ", root / "summary")


if __name__=="__main__":
    progress(Path("results/six_v1"))
    tweet = Path("results/tweet_v1")
    if (tweet/"status.json").exists():
        print("\n  TurkishBERTweet")
        progress(tweet)
