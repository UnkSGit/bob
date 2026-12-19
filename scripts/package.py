"""Package only the listed public files, with fixed ZIP metadata."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
dist = root / "dist"
exe = dist / "bob.exe"
archive = dist / "bob-windows-x64.zip"
with ZipFile(archive, "w", ZIP_DEFLATED) as z:
    for path in (exe, root / "LICENSE", root / "scripts/LICENSE-libm.txt",
                 root / "scripts/QUICKSTART.md", root / "examples/rounded_edges.pipe"):
        data = path.read_bytes() if path == exe else path.read_text(encoding="utf8").encode()
        z.writestr(ZipInfo(path.name), data, compress_type=ZIP_DEFLATED)
(dist / "SHA256SUMS.txt").write_bytes("".join(
    f"{sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in (exe, archive)
).encode())
