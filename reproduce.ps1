param(
    [string]$Python = "",
    [switch]$SubmissionReady
)

# Rebuild the manuscript and run every audit. Exits non-zero if any step fails.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

if (-not $Python) {
    $venv = Join-Path $root ".venv\Scripts\python.exe"
    if (Test-Path $venv) { $Python = $venv } else { $Python = "python" }
}
Write-Host "python: $Python"

$steps = @(
    @{ n = "rebuild manuscript";  a = @("scripts\p44_build_manuscript.py") },
    @{ n = "number audit";        a = @("scripts\p29_section_number_audit.py") },
    @{ n = "claim assertions";    a = @("scripts\p9_skeleton_claims_check.py") },
    @{ n = "journal format";      a = @("scripts\p45_manuscript_check.py") },
    @{ n = "word-count identity"; a = @("scripts\p50_count_probe.py") },
    @{ n = "build supplement";   a = @("scripts\p46_additional_file.py") },
    @{ n = "supplementary tables"; a = @("scripts\p51_supplementary_check.py") },
    @{ n = "review PDF";         a = @("scripts\p53_typeset_pdf.py") },
    @{ n = "portal contents";    a = @("scripts\p27_check_portal.py") },
    @{ n = "metadata round-trip"; a = @("scripts\p49_selftest.py") },
    @{ n = "repository hygiene"; a = @("scripts\p55_prepush_audit.py") },
    @{ n = "tests";               a = @("-m", "pytest", "-q") }
)

if ($SubmissionReady) {
    $steps += @{ n = "metadata required"; a = @("scripts\p49_apply_metadata.py", "--check") }
    $steps += @{ n = "submission gate";   a = @("scripts\p45_manuscript_check.py", "--submission-ready") }
}

$failed = @()
foreach ($s in $steps) {
    Write-Host ""
    Write-Host ("=== " + $s.n + " ===")
    $callArgs = $s.a
    & $Python @callArgs
    if ($LASTEXITCODE -ne 0) {
        Write-Host ("FAILED: " + $s.n + " (exit " + $LASTEXITCODE + ")")
        $failed += $s.n
    }
}

Write-Host ""
if ($failed.Count -eq 0) {
    Write-Host ("all " + $steps.Count + " steps passed")
    exit 0
} else {
    Write-Host ($failed.Count.ToString() + " step(s) failed:")
    $failed | ForEach-Object { Write-Host ("  - " + $_) }
    exit 1
}
