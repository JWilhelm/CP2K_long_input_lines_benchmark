# CP2K benchmark: input lines that are longer than the limit

## What is wrong

CP2K keeps 2048 characters of a line of the input file. The rest of a longer line was ignored without a message. A long list of atoms
is then incomplete: in `fixed_atoms_02696`, 700 atoms shall be fixed and 162 of them move. Two other limits had the same effect:

- a line with a variable (`${NAME}` or `$NAME`) was cut after 1024 characters when the value of the variable was inserted;
- the text after `@SET` (name and value of a variable) is cut after 1024 characters.

Reported in the CP2K Google Group: https://lists.cp2k.org/archives/cp2k-user/2023-July/019064.html

## The change

CP2K stops with an error message when more than blanks or a comment would be cut from a line. This holds for the input file, for files
included with `@INCLUDE` and for a file read with `&EXT_RESTART`. Lines with variables can now have 2048 characters like all others.
Data files (for example xyz files) are read as before: they can have long comment lines or columns that are not used.

Two constructed cases are still cut without a message:

- 2048 or more blanks directly behind character 2048 and then more data (`limit_of_blanks_then_data`);
- a line with a variable that has a comment character as default value, `${B-#}` (`comment_character_as_default_value`).

## Test set

90 inputs (`make_inputs.py`), each run with 1 and 2 MPI processes. 71 of them were fixed before the first run; 19 (group 10 in the
script) were added after reviews of the first versions of the change. No case was removed. System: 2744 argon atoms, Lennard-Jones
potential, 10 steps of molecular dynamics.

- lines of 2040, 2047, 2048, 2049, 2696 and 10000 characters with `FIXED_ATOMS LIST`, `EXTERNAL_POTENTIAL ATOMS_LIST`,
  `DEFINE_REGION LIST` and `FIXED_ATOMS MOLNAME`; the lists of fixed atoms also on short lines and as a range (reference)
- long lines whose end is only a comment or blanks; other positions of the cut; continuation lines; variables; included files;
  a skipped `@IF` block; Windows line ends; coordinates in the input and in an xyz file; a file read with `&EXT_RESTART`

After the first runs one thing was changed in the inputs: the function of the external potential depends slightly on x, because a constant
function could not show that atom 53 was used instead of atom 536 (`external_potential_02049`).

A case is right when all entries of the list are used, or, if data are beyond the limit, when CP2K stops with the new message. In three
controls a variable is not set: CP2K has to stop with its message about the variable, before and after the change. How this
is measured is described in `make_table.py`.

## Result

Right: 52 of 90 inputs with the current CP2K master, 88 of 90 with the change; 1 and 2 MPI processes give the same.
With the current CP2K master, 36 inputs silently use an incomplete list and 2 stop with a message that does not name the cause.
With the change, 30 stop with the new message and 6 (variables, list within 2048 characters) are read completely; the 2 cases named above are left.
No input that was right before is wrong with the change.

`table_all_cases.md` has all cases.

## Time to read an input

97336 argon atoms (`make_reading_time_inputs.py`), one process, mean of five runs of `cp2k.psmp -c` with the coordinates in the input:
0.95 s before and after. An xyz file with these atoms (routine `parser_read_line_low`, fastest of several runs): 0.03 s before and after.

## Files and how to repeat it

- `make_inputs.py` writes `inputs/`; `run_all.sh <cp2k.psmp> <output folder> <MPI ranks> <cases at the same time>` runs all cases
- `make_table.py <folder with the four output folders>` writes `table_all_cases.md`
- `outputs.tar.xz`: outputs, energies and trajectories of all runs
- `regtests.txt`: result of the CP2K regression tests with the change

Versions: CP2K master of 22 December 2026 (45d27ec) without and of 23 December 2026 (a959cb8) with the change; the files that
read the input are the same in both. GCC 14.3, Open MPI. Account name and paths in the outputs are replaced by neutral ones (`neutral_paths.py`).
