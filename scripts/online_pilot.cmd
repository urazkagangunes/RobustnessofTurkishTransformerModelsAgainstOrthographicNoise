@echo off
setlocal
pushd "%~dp0.." || exit /b 1
set "PYTHON=.venv-research\Scripts\python.exe"
set "PILOT=results\llm_pilot_v2"
set "STATUS=0"
if not exist "%PYTHON%" goto missing
echo FSMTSAD v2 - validation only. Six source texts, 40 distinct inputs.
echo OpenCode Jev Free will receive the texts without labels or row IDs.
"%PYTHON%" -X utf8 -m scripts.llm_pilot --check
if errorlevel 1 goto missing
set "OPENCODE_API_KEY="
"%PYTHON%" -X utf8 -u -m robustness llm --data "%PILOT%" --system jev --split validation --limit 40 --output "%PILOT%\predictions\jev.jsonl"
if errorlevel 1 set "STATUS=1"
if not defined OPENAI_API_KEY goto nokey
choice /C YN /N /M "GPT-6 Luna uses the paid OpenAI API for up to 40 inputs. Continue? [Y/N] "
if not "%errorlevel%"=="1" goto finish
"%PYTHON%" -X utf8 -u -m robustness llm --data "%PILOT%" --system openai --split validation --limit 40 --output "%PILOT%\predictions\openai.jsonl"
if errorlevel 1 set "STATUS=1"
goto finish
:nokey
echo GPT skipped. OPENAI_API_KEY is not set. No paid API call made.
goto finish
:missing
echo Python or the verified pilot is missing. See README.md.
set "STATUS=1"
:finish
if "%STATUS%"=="1" echo An error occurred. Completed requests are cached.
popd
pause
exit /b %STATUS%
