param(
  [string]$Model = "gpt-6.3-astra",
  [string]$Effort = "high",
  [string[]]$Weeks = @("week_02","week_03","week_04","week_05","week_06","week_07","week_08","week_09","week_10","week_11"),
  [switch]$SkipMocks
)

Set-Location "$HOME\revision-studio"
New-Item -ItemType Directory -Force -Path "logs" | Out-Null

$weekTemplate = Get-Content "$PWD\prompts\week_compile_template.txt" -Raw

foreach ($w in $Weeks) {
  Write-Host "`n========================================" -ForegroundColor Cyan
  Write-Host "Compiling $w with $Model ($Effort)..." -ForegroundColor Cyan
  Write-Host "========================================" -ForegroundColor Cyan

  $prompt = $weekTemplate.Replace("__WEEK__", $w)
  $logFile = "logs\compile_$w.log"

  $prompt | codex exec --trust -s workspace-write -c approval_policy=never -m $Model -c "model_reasoning_effort=$Effort" - 2>&1 | Tee-Object -FilePath $logFile
  if ($LASTEXITCODE -ne 0) {
    Write-Host "STOPPED on $w (exit code $LASTEXITCODE). Check $logFile and PROGRESS_CHECKPOINT.md." -ForegroundColor Red
    exit $LASTEXITCODE
  }

  git add .
  git commit -m "Checkpoint: compiled and verified 4CCS1FC1 $w" | Out-Null
  $hash = git rev-parse --short HEAD
  Write-Host "=== CHECKPOINT SAVED: $w (git commit $hash) ===" -ForegroundColor Green
}

if (-not $SkipMocks) {
  Write-Host "`n========================================" -ForegroundColor Cyan
  Write-Host "Rebuilding Full-Module Mock Exams 1 & 2 across Weeks 1-11..." -ForegroundColor Cyan
  Write-Host "========================================" -ForegroundColor Cyan

  $mockPrompt = Get-Content "$PWD\prompts\mock_compile_template.txt" -Raw
  $mockPrompt | codex exec --trust -s workspace-write -c approval_policy=never -m $Model -c "model_reasoning_effort=$Effort" - 2>&1 | Tee-Object -FilePath "logs\compile_mocks.log"
  if ($LASTEXITCODE -eq 0) {
    git add .
    git commit -m "Checkpoint: completed 4CCS1FC1 Weeks 1-11 + Full-Module Mock Exams 1 & 2" | Out-Null
    Write-Host "`n=== ALL 11 WEEKS + MOCK EXAMS COMPLETE ===" -ForegroundColor Green
  }
}