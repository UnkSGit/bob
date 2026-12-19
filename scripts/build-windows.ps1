$ErrorActionPreference = 'Stop'
Push-Location "$PSScriptRoot\.."
$previous = $env:RUSTFLAGS
try {
    python scripts/generate.py
    if ($LASTEXITCODE) { throw 'Generation failed' }
    $target = 'x86_64-pc-windows-msvc'
    $env:RUSTFLAGS = '-Aunused -Aunused_comparisons -Ctarget-feature=+crt-static -Clink-arg=/STACK:33554432 -Clink-arg=/Brepro'
    cargo build --manifest-path scripts/Cargo.toml --locked --release --target $target --target-dir target
    if ($LASTEXITCODE) { throw 'Windows build failed' }
    New-Item -ItemType Directory -Force dist | Out-Null
    Copy-Item "target/$target/release/bob.exe" dist/bob.exe -Force
} finally {
    $env:RUSTFLAGS = $previous
    Pop-Location
}
