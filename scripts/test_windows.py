"""Exercise the public CLI and the extracted portable build with Python's standard library."""
import json
import math
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT / "bench"))
import check_glb


def run(*args, data=None, status=0):
    result = subprocess.run([exe, *args], input=data, capture_output=True, timeout=60,
                            cwd=tmp, env=env)
    assert result.returncode == status, (args, result.returncode, result.stderr, result.stdout[:200])
    return result


def evaluate(*args, **kwargs):
    result = run("eval", "--json", *args, **kwargs)
    report = json.loads(result.stdout)
    assert report["ok"] == (result.returncode == 0), report
    return report


with tempfile.TemporaryDirectory(prefix="Bob \u96ea ") as folder:
    tmp = Path(folder)
    env = dict(os.environ, PATH=str(Path(os.environ["SystemRoot"]) / "System32"))
    exe = tmp / "bob.exe"
    if "--zip" in sys.argv:
        with zipfile.ZipFile(DIST / "bob-windows-x64.zip") as archive:
            assert set(archive.namelist()) == {"bob.exe", "LICENSE", "LICENSE-libm.txt",
                                               "QUICKSTART.md", "rounded_edges.pipe"}
            archive.extractall(tmp)
        assert exe.read_bytes() == (DIST / "bob.exe").read_bytes()
    else:
        shutil.copy(DIST / "bob.exe", exe)
    pe = exe.read_bytes()
    offset = struct.unpack_from("<I", pe, 60)[0]
    assert pe[offset:offset+6] == b"PE\0\0\x64\x86"
    assert b"usage:" in run("--help").stdout == run("help").stdout
    assert run("--version").stdout == run("version").stdout == b"bob 0.1.3\n"
    assert b"box" in run("spec").stdout
    assert evaluate("-", data=b"a = box(1,1,1)\r\n")["parts"]["a"]["volume"] == 1
    assert evaluate("-", data=b"x = broken()", status=1)["error"]
    for args in [("eval", "missing.pipe"), ("inspect", "missing.obj"), ("render",), ("unknown",)]:
        bad = run(*args, status=1)
        assert not bad.stdout and bad.stderr.startswith(b"error:")
    for case in ("54_expr_deep_parens", "55_expr_deep_chain"):
        evaluate(ROOT / "bench/cases" / (case + ".pipe"), status=1)
    parts = evaluate(ROOT / "bench/cases/57_bevel_fill_slit_translate.pipe")["parts"]
    assert all(p["watertight"] for p in parts.values())
    assert math.isclose(parts["A"]["volume"], parts["A_t"]["volume"], rel_tol=1e-5)
    for task in sorted((ROOT / "bench/tasks").glob("*.pipe")):
        assert evaluate(task)["parts"], task
    example = tmp / "rounded_edges.pipe"
    if not example.exists():
        shutil.copy(ROOT / "examples" / example.name, example)
    scene = tmp / "caf\u00e9 \u6a21\u578b.pipe"
    scene.write_bytes(example.read_text(encoding="utf8").replace("\n", "\r\n").encode())
    glb = scene.with_suffix(".GLB")
    report = evaluate("--scene", "--out", glb, "--out", "a.OBJ", "--out", "a.STL", scene)
    assert len(report["parts"]) == 4 and report["lights"] == 2 and str(glb) in report["written"]
    assert all(p["watertight"] for p in report["parts"].values())
    errors, _ = check_glb.check(glb)
    assert not errors, errors
    for path in ("a.OBJ", "a.STL"):
        assert b"WT=ok" in run("inspect", path).stdout
    run("render", "--size", "96x54", "--spp", "2", "--out", "test.png", example)
    png = (tmp / "test.png").read_bytes()
    assert png.startswith(b"\x89PNG\r\n\x1a\n") and struct.unpack(">II", png[16:24]) == (96, 54)
    for ext, magic in [("gif", b"GIF"), ("y4m", b"YUV4MPEG2")]:
        path = tmp / ("clip." + ext)
        run("render", "--frames", "2", "--size", "64x36", "--spp", "1", "--out", path,
            ROOT / "examples/animation.pipe")
        assert path.read_bytes().startswith(magic)
print("Windows CLI, benchmark tasks, geometry and rendering passed")
