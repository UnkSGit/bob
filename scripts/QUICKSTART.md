# Bob for Windows x64

Experimental community port of Bob 0.1.3. The executable is unsigned.
Extract this ZIP and open PowerShell in the extracted folder.

~~~powershell
.\bob.exe --version
.\bob.exe eval --scene --json --out model.glb .\rounded_edges.pipe
.\bob.exe render --out preview.png --size 640x360 --spp 16 .\rounded_edges.pipe
~~~

Open model.glb in a glTF viewer. Run .\bob.exe spec for the modeling language
and .\bob.exe --help for export, inspection and animation options.
Use UTF-8 scripts. Relative texture paths start in the working directory.

Only bob.exe is required at runtime. Keep the license notices when redistributing.
This Rust build does not carry Rattle's formal verification guarantees.
