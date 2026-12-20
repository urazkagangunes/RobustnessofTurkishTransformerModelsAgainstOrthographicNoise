param(
    [string]$Python = ".\.venv-research\Scripts\python.exe",
    [string]$Data = "data/fsmtsad_v2",
    [string]$CheckpointRoot = "data/checkpoints",
    [string]$Output = "results/encoders_v2",
    [int[]]$Seeds = @(42, 43, 44),
    [int]$Epochs = 3,
    [int]$BatchSize = 4,
    [int]$GradientAccumulation = 4,
    [int]$CpuThreads = 4,
    [switch]$Cpu,
    [switch]$Fp16
)
$ErrorActionPreference = "Stop"
$env:OMP_NUM_THREADS = [string]$CpuThreads
$env:MKL_NUM_THREADS = [string]$CpuThreads
$env:HF_HUB_DISABLE_TELEMETRY = "1"
$hostFlags = @()
if ($Cpu) { $hostFlags += "--cpu" }
if ($Fp16) { $hostFlags += "--fp16" }

foreach ($seed in $Seeds) {
    foreach ($encoder in @("berturk", "electra")) {
        $base = Join-Path $CheckpointRoot $encoder
        if (!(Test-Path -LiteralPath (Join-Path $base "config.json"))) {
            throw "Base checkpoint missing at $base"
        }
        foreach ($regime in @("clean", "augmented")) {
            $run = Join-Path $Output "$encoder-$regime-$seed"
            if (Test-Path -LiteralPath (Join-Path $run "metadata.json")) {
                $metadata = Get-Content -LiteralPath (Join-Path $run "metadata.json") -Raw | ConvertFrom-Json
                if ($metadata.train_sha256 -ne (Get-FileHash -LiteralPath (Join-Path $Data "train.jsonl")).Hash -or
                    $metadata.validation_sha256 -ne (Get-FileHash -LiteralPath (Join-Path $Data "validation_clean.jsonl")).Hash) {
                    throw "Checkpoint uses different data. Choose a new output folder for $run"
                }
                Write-Output "Completed checkpoint present at $run"
                continue
            }
            $resume = @()
            if (Test-Path -LiteralPath (Join-Path $run "training.json")) {
                $resume = @("--resume")
            }
            Write-Output "$(Get-Date -Format s) Starting $run"
            & $Python -u -m robustness train --data $Data --base-model $base --output $run `
                --encoder $encoder --regime $regime --seed $seed --epochs $Epochs --batch-size $BatchSize `
                --gradient-accumulation $GradientAccumulation @hostFlags @resume
            if ($LASTEXITCODE -ne 0) {
                throw "Training failed for $run with exit code $LASTEXITCODE"
            }
        }
    }
}

