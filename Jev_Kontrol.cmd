@echo off
setlocal
pushd "%~dp0" || exit /b 1
echo Jev 1.13 Free - OpenCode - TurkishSentimentComparison pilotu
echo Tek bir ornek cumle gonderilir. Veri seti acilmaz.
if not exist ".venv-research\Scripts\python.exe" (
    echo Proje Python ortami bulunamadi. README.md dosyasindaki kurulumu kontrol et.
    popd
    pause
    exit /b 1
)
".venv-research\Scripts\python.exe" -X utf8 -m scripts.check_jev --reference --output results/jev_connection.json
set "probe_status=%errorlevel%"
popd
pause
exit /b %probe_status%
