#!/usr/bin/env python3
"""Reads the outputs of all cases and writes table_all_cases.md.

Usage: python3 make_table.py <folder with outputs_current_master_1_rank, outputs_current_master_2_ranks, outputs_pull_request_1_rank, ...>
Number in the table: entries of the list that CP2K did not use although they are in the input:
  fixed atoms            atoms of the list that are not at their start position after 10 steps (more than 0.00001 Angstrom away)
  external potential     an atom of the list at the position x adds 1 + 0.000001 x Hartree to the potential energy: the energy gives the
                         number of atoms and, when the number is right, whether they are the atoms of the list
  names, temperature     entries of the list that are missing or different when CP2K prints the input again (cp2k.psmp -e)
"""
import json
import pathlib
import re
import sys

here = pathlib.Path(__file__).resolve().parent
top = pathlib.Path(sys.argv[1])
cases = json.loads((here / "inputs" / "cases.json").read_text())
start = [[float(x) for x in line.split()[1:4]] for line in (here / "inputs/fixed_atoms_02040/coordinates.inc").read_text().split("\n") if line]
BOHR = 0.529177210903  # Angstrom
MESSAGE = "is longer than the limit of"


def potential_energy_step_0(folder):
    return float((folder / "argon-1.ener").read_text().split("\n")[1].split()[4])


def result(folder, name, case):
    """number of unused entries of the list, or why the run stopped"""
    text = (folder / name / "run.out").read_text(errors="replace")
    if "[ABORT]" in text:
        lines = text.split("\n")
        first = next(i for i, line in enumerate(lines) if "[ABORT]" in line)
        message = " ".join(line[10:78].strip() for line in lines[max(0, first - 4):first + 6])  # columns 0 to 9: the drawing
        return "message" if MESSAGE in message else "variable" if "not defined in file" in message else "other message"
    kind, _, keyword = case["measure"].partition(" ")
    if kind == "echo":
        block = re.sub(r"\\\s*\n", " ", text)
        section = block[block.index("&DEFINE_REGION" if keyword == "LIST" else "&FIXED_ATOMS"):]
        entries = re.search(rf"^\s*{keyword}\s+(.*)$", section, re.M).group(1).replace('"', "").split()
        if keyword == "LIST":
            entries = [i for e in entries for i in (range(int(e.split("..")[0]), int(e.split("..")[-1]) + 1))]
            wanted = list(range(1, case["atoms"] + 1))
        elif name == "exclamation_mark_in_quotes":
            wanted = ["A!1"] + [f"M{i}" for i in range(2, case["atoms"] + 1)]
        else:
            wanted = [f"M{i}" for i in range(1, case["atoms"] + 1)]
        return len(set(wanted) - set(entries))
    if "PROGRAM ENDED" not in text:
        return "no end"
    if kind == "external":
        energy = potential_energy_step_0(folder / name) - potential_energy_step_0(folder / "fixed_atoms_02040")
        number = round(energy)
        expected = case["atoms"] + 1.0e-6 * sum(p[0] for p in start[:case["atoms"]]) / BOHR
        return case["atoms"] - number if number != case["atoms"] else int(abs(energy - expected) > 1.0e-6)
    last = (folder / name / "argon-pos-1.xyz").read_text().rstrip("\n").split("\n")[-len(start):]
    end = [[float(x) for x in line.split()[1:4]] for line in last]
    return sum(max(abs(p - q) for p, q in zip(a, b)) > 1.0e-5 for a, b in zip(start[:case["atoms"]], end))


def text_of(value, case):
    return {"message": "stops with the message", "other message": "stops with another message", "variable": "stops: variable not defined", "no end": "ends without a message"}.get(
        value, "right" if value == 0 else f"{value} of {case['atoms']} not used")


VERSIONS = (("the current CP2K master", "outputs_current_master"), ("this pull request", "outputs_pull_request"))
rows, right = [], {}
for name, case in cases.items():
    cells = []
    for title, folder in VERSIONS:
        values = [result(top / f"{folder}_{ranks}", name, case) for ranks in ("1_rank", "2_ranks")]
        wanted = "message" if case["data_lost"] else "variable" if case["unset_variable"] else 0
        ok = [v == wanted for v in values]
        right.setdefault(folder, []).append(all(ok))
        cells.append(text_of(values[0], case) if values[0] == values[1] else " / ".join(text_of(v, case) for v in values))
    rows.append(f"| `{name}` | {case['what']} | {case['longest_line']} | {'yes' if case['data_lost'] else 'no'} | {cells[0]} | {cells[1]} |")
summary = [f"{title}: {sum(right[f])} of {len(cases)} cases right" for title, f in VERSIONS]
summary += [f"{title}: {sum(r for r, c in zip(right[f], cases.values()) if c['data_lost'])} of {sum(c['data_lost'] for c in cases.values())}"
            " cases right in which data are beyond the limit" for title, f in VERSIONS]
(here / "table_all_cases.md").write_text(
    "# All test cases\n\nEvery case was run with 1 and 2 MPI ranks; one entry means that both give the same.\n\n"
    + "".join(f"- {s}\n" for s in summary)
    + "\n| case | what | longest line in characters | data beyond the limit | the current CP2K master | this pull request |\n|---|---|---|---|---|---|\n"
    + "\n".join(rows) + "\n")
print("\n".join(summary))
