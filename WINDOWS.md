# Windows x64 community port

This experimental console build tracks Bob 0.1.3 at
[e1be9c1](https://github.com/Bndrwe/bob/commit/e1be9c1441e54beb44ea0f7062d32d25340d833d).
The upstream WSL installer, Linux distribution, Rattle sources, proofs and Bazel
targets are unchanged. For a portable download see the Windows x64 workflow
artifact on this branch. Extract the inner ZIP and follow [the quick start](scripts/QUICKSTART.md).

## Build from a clean checkout

Use Windows x64, PowerShell, Python 3.12 on PATH as python, Rust 1.100.1
with Cargo and the x86_64-pc-windows-msvc target, Visual Studio 2022 Build
Tools with Desktop development with C++ and a Windows SDK. The first build
downloads libm from crates.io. The lock file pins its version and checksum.

~~~powershell
rustup toolchain install 1.100.1-x86_64-pc-windows-msvc --profile minimal
$env:RUSTUP_TOOLCHAIN = '1.100.1-x86_64-pc-windows-msvc'
.\scripts\build-windows.ps1
.\scripts\test-windows.ps1
python scripts/package.py
.\scripts\test-windows.ps1 -Zip
Get-Content .\dist\SHA256SUMS.txt
~~~

The release build writes dist/bob.exe. Packaging adds dist/bob-windows-x64.zip
and SHA256SUMS.txt. Compare both files with Get-FileHash -Algorithm SHA256.
Compiler and SDK revisions can change the hashes. The binary links the CRT
statically, reserves 32 MiB for the main stack and uses the Windows console.
The executable runs alone. No developer tools are required at runtime.

## Translation and limits

[Rattle](https://github.com/anthropics/rattle) targets x86-64 Linux.
The generator checks the complete source manifest after normalizing line endings,
then emits a temporary Rust crate under target/windows. Rust does not check
Rattle contracts, termination, confinement or proof obligations. Runtime mesh
checks and GLB packing still come from the kernel. Drop derives and
Unconditional bounds are removed. Rust owns destruction and enforces its
thread safety rules. A panic in a render worker propagates through join.

IEEE f64 carries NaNs in place of MaybeNan. The bit round-trip stays intact.
Rust casts truncate and saturate float-to-integer conversions, map NaN to
zero for integer casts and round to f32 for export. The original i64 clamp
remains. Sine and cosine use libm 0.2.15 because MSVC math exceeded the
upstream volume tolerance in case 57. Other floating-point and timing results
may vary. The newer upstream smoothing algorithm (04d8c5a) can change
vertex normals compared with earlier builds.

Frame numbering accepts either Windows path separator. IO diagnostics use
Windows error descriptions. A failed stdout or stderr write exits with status 1
instead of invoking a Linux-specific abort. Normal command errors retain
upstream handling, including JSON script errors and stderr for missing files.

## Test coverage

The test command runs upstream GLB validator tests and MCP integration,
all 32 benchmark scripts, deep-expression rejection, translated bevel volume,
CLI and stream checks, JSON, GLB, OBJ, STL, PNG, GIF and Y4M.
The ZIP check extracts into a Unicode path and limits the child's PATH to
System32. This is an isolation check on a development host or CI runner.
It does not certify a pristine Windows installation.

Local validation also evaluated and rendered all 19 public examples at
reduced resolution with the optional HDR and photo assets. The upstream
fuzzer ran with Windows adaptations in a temporary copy (no POSIX resource
limit or preexec_fn, Sculta disabled). Bob-only checks passed for 300 seeds,
58 applicable cases and seven historical repros. Three Sculta-only cases
and all cross-engine comparisons remain unverified. The Rattle proof suite
requires the upstream toolchain.

## Updating the port

1. Compare the new upstream revision with the base above, especially src,
   kernel/src and any new modules or proof syntax. Keep the original build intact.
2. Run python scripts/generate.py. A source mismatch stops generation and
   prints the candidate manifest. Review every change and update the scoped
   translation rules before replacing scripts/windows-sources.sha256 with
   the reviewed manifest (ASCII, one entry per line).
3. Update the Cargo package and CLI test versions when Bob changes. Audit
   generated Rust, rerun both test modes from a clean checkout, repeat the
   geometry comparisons and inspect PE imports with dumpbin /dependents.
   Update this base revision and validation notes before publishing.
