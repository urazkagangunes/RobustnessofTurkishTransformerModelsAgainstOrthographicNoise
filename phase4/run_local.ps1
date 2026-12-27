param(
    [ValidateSet("llama", "deepseek", "bilge", "gpt-oss")]
    [string[]]$Models = @("llama","deepseek","bilge","gpt-oss"),
    [int]$Limit = 2280
)
$ErrorActionPreference = 'Stop'
$project = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$python = Join-Path $project '.venv-research\Scripts\python.exe'
$stage3 = Join-Path $project 'results\phase3'
$work = Join-Path $stage3 'run'
$evaluation = Join-Path $stage3 'evaluation'
$shared = Join-Path $evaluation 'test\shared'
$morph = Join-Path $HOME 'PycharmProjects\TurkishSentimentComparison\.venv\Lib\site-packages'
$logs = Join-Path $project 'results\phase4\logs'
[System.IO.Directory]::CreateDirectory($logs) | Out-Null
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:HF_HUB_OFFLINE = '1'
$env:HF_HUB_DISABLE_TELEMETRY = '1'
$env:TOKENIZERS_PARALLELISM = 'false'
$env:OMP_NUM_THREADS = '4'
$lock = '4e49c711741a9715e3c52039fdebfecf65a94c25ecc2a3f3ebffe9b0c7618c20'
$sample = 'd9df3ac3450edee410182801aa9a27550927552f4b06cf52e3eb27d1c07aa3b1'
if ($Limit -lt 1 -or $Limit -gt 2280) { throw 'Invalid request budget' }
$failed = @()
Push-Location -LiteralPath $work
try {
    $guard = [System.IO.File]::Open((Join-Path $logs 'local.lock'), 'OpenOrCreate','ReadWrite','None')
    foreach ($system in $Models) {
        if ((Get-FileHash -LiteralPath 'protocol/phase2_lock.json').Hash -ne $lock -or
            (Get-FileHash -LiteralPath (Join-Path $shared 'test.jsonl')).Hash -ne $sample) {
            throw 'Unexpected frozen inputs'
        }
        $stamp = Get-Date -Format 'yyyyMMdd_HHmmss'
        $log = Join-Path $logs "$system-$stamp.log"
        Write-Output "Starting $system $stamp"
        & $python -B -X utf8 -u -m scripts.phase2_benchmark llm --split test --release --out $evaluation --morph-packages $morph --system $system --limit $Limit |
            ForEach-Object { "$(Get-Date -Format o) $_" } | Tee-Object -FilePath $log
        $code = $LASTEXITCODE
        Write-Output "Finished $system $(Get-Date -Format o) exit=$code"
        if ($code -ne 0) { $failed += $system }
    }
} finally {
    if ($guard) { $guard.Dispose() }
    Pop-Location
}
if ($failed.Count) { throw "Unfinished systems: $($failed -join ', ')" }
