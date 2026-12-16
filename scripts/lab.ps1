$ErrorActionPreference = "Stop"
$step = $args[0]
$options = @($args | Select-Object -Skip 1)
if (!$step -or $args -contains '--help' -or $args -contains '-h') {
    Write-Output "Usage: .\scripts\lab.ps1 <step> [option]"
    Write-Output "Steps: install, start, seed, run-etl, test, report, stop"
    Write-Output "run-etl-validations runs steps 3-6. verify runs steps 1-7."
    Write-Output "Test options: --regression (default), --smoke, --reconciliation, --data-quality, --incremental"
    exit 0
}
if ($options.Count -and $step -ne 'test') { throw "Only test accepts suite flags." }
function Invoke-LedgerCompose {
    & docker compose @args
    if ($LASTEXITCODE -ne 0) { throw "Docker Compose failed with exit code $LASTEXITCODE" }
}
Push-Location (Join-Path $PSScriptRoot '..')
try {
    Write-Output "Territory Ledger | $step"
    switch ($step) {
        'install' { Invoke-LedgerCompose pull db; Invoke-LedgerCompose build verify }
        'start' { Invoke-LedgerCompose up -d --wait db }
        'stop' { Invoke-LedgerCompose down }
        'verify' {
            Invoke-LedgerCompose pull db
            Invoke-LedgerCompose build verify
            try {
                Invoke-LedgerCompose up -d --wait db
                Invoke-LedgerCompose run --rm --no-deps -T verify python -m scripts.stages run-etl-validations
            } finally { Invoke-LedgerCompose down }
        }
        default {
            if ($step -notin @('seed','run-etl','test','report','run-etl-validations')) { throw "Unknown step" }
            Invoke-LedgerCompose run --rm --no-deps -T verify python -m scripts.stages $step @options
        }
    }
} finally { Pop-Location }
