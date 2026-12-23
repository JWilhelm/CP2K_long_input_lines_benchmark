#!/usr/bin/env python3
"""Two inputs with 97336 argon atoms: coordinates in the input and in an xyz file (energy, Lennard-Jones). Usage: make_reading_time_inputs.py <folder>"""
import pathlib
import sys

EDGE, A = 46, 4.2
folder = pathlib.Path(sys.argv[1])
folder.mkdir(parents=True, exist_ok=True)
lines = ["Ar %.6f %.6f %.6f" % (i * A, j * A, k * A) for i in range(EDGE) for j in range(EDGE) for k in range(EDGE)]
base = (pathlib.Path(__file__).resolve().parent / "inputs/fixed_atoms_02040_range/run.inp").read_text()
base = base.replace("RUN_TYPE MD", "RUN_TYPE ENERGY\n  &TIMINGS\n    THRESHOLD 0.0\n  &END TIMINGS")
base = base.replace("ABC %.1f %.1f %.1f" % ((14 * A,) * 3), "ABC %.1f %.1f %.1f" % ((EDGE * A,) * 3))
block = "    &COORD\n@INCLUDE 'coordinates.inc'\n    &END COORD\n"
assert block in base
(folder / "in_input.inp").write_text(base.replace("@INCLUDE 'coordinates.inc'", "\n".join(lines)))
(folder / "in_xyz.inp").write_text(base.replace(block, "").replace(
    "CONNECTIVITY OFF", "CONNECTIVITY OFF\n      COORD_FILE_FORMAT XYZ\n      COORD_FILE_NAME argon.xyz"))
(folder / "argon.xyz").write_text(f"{len(lines)}\nargon\n" + "\n".join(lines) + "\n")
