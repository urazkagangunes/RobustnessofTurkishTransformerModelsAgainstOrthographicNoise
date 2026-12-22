@echo off
setlocal
cd /d "%~dp0"
echo TurkishBERTweet - VRLLab - Hugging Face - 660 MB
echo Sadece model dosyalari indirilir. Veri seti acilmaz. Egitim baslamaz.
".venv-research\Scripts\python.exe" -X utf8 -u -m scripts.fetch_tweet
if errorlevel 1 (
  echo Indirme tamamlanamadi. Ag baglantisi duzeldiginde ayni dosyayi tekrar acin.
  pause
  exit /b 1
)
echo Tamamlandi.
pause
