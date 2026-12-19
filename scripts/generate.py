"""Generate the Windows crate from the reviewed Bob source set."""
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "target" / "windows"
LOCK = Path(__file__).with_name("windows-sources.sha256")


def translate(name, source):
    def edit(old, new):
        nonlocal source
        if source.count(old) != 1:
            raise ValueError(f"{name}: expected one occurrence of {old!r}")
        source = source.replace(old, new)

    if name in ("main", "kernel"):
        edit('#![targets("x86_64-linux")]', "")
    if name == "main":
        source += "\nmod kernel;\n"
    if name == "kernel":
        edit("ghost { from std.List use Mem, Nodup };", "")
        source, count = re.subn(r"(?m)^    ensures \{ .* \}$", "", source)
        if count != 9:
            raise ValueError("Review kernel contracts")
    if name in ("export", "mesh"):
        edit("kernel::", "crate::kernel::")
    if name == "real":
        edit("use std::num::MaybeNan;", "")
        edit("MaybeNan::new(x)", "x")
        edit("-> MaybeNan<f64>", "-> f64")
        edit("x: MaybeNan<f64>", "x: f64")
        for op in ("sin", "cos"):
            edit(f"Real(self.0.{op}())", f"Real(libm::{op}(self.0))")
        cast = "std::num::casts::FloatCast::cast"
        edit(f"{cast}(x)", "x as i64")
        for ty in ("usize", "f32"):
            edit(f"-> {ty} {{\n        {cast}(self.0)", f"-> {ty} {{\n        self.0 as {ty}")
    if name == "render":
        edit(" + Sync + Unconditional", " + Sync")
        edit(" + Unconditional + Drop", "")
        edit("hd.join()", 'hd.join().expect("render worker panicked")')
    if name == "cli":
        # Rattle's abort_at matches Linux errno values. Report Windows IO errors directly.
        start = source.index("core::panicking::abort_at(")
        end = source.index(");", start) + 2
        edit(source[start:end], 'complain(&format!("failed printing to stdout: {e}"));\n        std::process::exit(1);')
        edit('core::panicking::abort_at("failed printing to stderr", b"");', 'std::process::exit(1);')
        edit("!path.span(i, path.len()).contains('/')",
             r"!path.span(i, path.len()).contains(['/', '\\'])")
    source = re.sub(r"(?m)^#\[(?:unconfined|total|derive\(Drop\))\]$", "", source)
    return re.sub(r"(?m)^#\[derive\(Drop, ", "#[derive(", source)


def main():
    sources = {p: p.read_text(encoding="utf-8") for p in sorted(
        [*ROOT.glob("src/**/*.rt"), *ROOT.glob("kernel/src/**/*.rt")])}
    manifest = "".join(f"{hashlib.sha256(s.encode()).hexdigest()}  {p.relative_to(ROOT).as_posix()}\n"
                       for p, s in sources.items())
    if not LOCK.exists() or LOCK.read_text() != manifest:
        print(manifest, end="")
        raise SystemExit("Bob sources changed. Review translation before updating windows-sources.sha256.")
    OUT.mkdir(parents=True, exist_ok=True)
    for path, source in sources.items():
        name = "kernel" if path.stem == "lib" else path.stem
        (OUT / f"{name}.rs").write_bytes(translate(name, source).encode())


if __name__ == "__main__":
    main()
