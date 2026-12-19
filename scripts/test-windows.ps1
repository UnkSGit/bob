param([switch]$Zip)
$ErrorActionPreference = 'Stop'
Push-Location "$PSScriptRoot\.."
$previous = $env:BOB
try {
    $env:BOB = (Resolve-Path dist/bob.exe).Path
    $options = @()
    if ($Zip) { $options += '--zip' }
    foreach ($test in 'bench/test_check_glb.py', 'tools/mcp/test_mcp.py') {
        python $test
        if ($LASTEXITCODE) { throw "$test failed" }
    }
    python scripts/test_windows.py @options
    if ($LASTEXITCODE) { throw 'Windows CLI tests failed' }
} finally {
    $env:BOB = $previous
    Pop-Location
}
