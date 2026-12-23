#!/usr/bin/env python3
"""Writes all inputs of the benchmark (folder inputs/) and the list of the cases (inputs/cases.json).

System: 2744 argon atoms (14 x 14 x 14), Lennard-Jones potential, 10 steps of molecular dynamics. The atoms are read from
coordinates.inc unless the case is about coordinates. Every case has one line (or one list) that is the subject of the test.
"""
import json
import pathlib
import random

LIMIT = 2048           # characters of an input line that CP2K keeps
EDGE = 14              # atoms along one edge
A = 4.2                # distance of neighbouring atoms in Angstrom
here = pathlib.Path(__file__).resolve().parent
random.seed(1)
atoms = [(i * A + random.uniform(-.1, .1), j * A + random.uniform(-.1, .1), k * A + random.uniform(-.1, .1))
         for i in range(EDGE) for j in range(EDGE) for k in range(EDGE)]
coordinate_lines = ["Ar %.6f %.6f %.6f" % p for p in atoms]

TEMPLATE = """{head}&GLOBAL
  PROJECT argon
  RUN_TYPE MD
  PRINT_LEVEL LOW
  SEED 3
&END GLOBAL
&MOTION
{constraint}
  &MD
    ENSEMBLE NVE
    STEPS 10
    TIMESTEP 2.0
    TEMPERATURE 150
{md}  &END MD
  &PRINT
    &TRAJECTORY
      &EACH
        MD 10
      &END EACH
    &END TRAJECTORY
    &RESTART OFF
    &END RESTART
  &END PRINT
&END MOTION
&FORCE_EVAL
  METHOD FIST
{external}  &MM
    &FORCEFIELD
      &CHARGE
        ATOM Ar
        CHARGE 0
      &END CHARGE
      &NONBONDED
        &LENNARD-JONES
          ATOMS Ar Ar
          EPSILON 119.8
          SIGMA 3.405
          RCUT 8.0
        &END LENNARD-JONES
      &END NONBONDED
    &END FORCEFIELD
    &POISSON
      &EWALD
        EWALD_TYPE NONE
      &END EWALD
    &END POISSON
  &END MM
  &SUBSYS
    &CELL
      ABC {edge} {edge} {edge}
    &END CELL
{coordinates}    &TOPOLOGY
      CONNECTIVITY OFF
{topology}    &END TOPOLOGY
  &END SUBSYS
&END FORCE_EVAL
{tail}"""
COORDINATES = "    &COORD\n@INCLUDE 'coordinates.inc'\n    &END COORD\n"

cases = {}


def fixed_atoms(lines):
    return "  &CONSTRAINT\n    &FIXED_ATOMS\n" + lines + "\n    &END FIXED_ATOMS\n  &END CONSTRAINT"


def case(name, what, atoms_in_list, data_lost, constraint="", files=None, measure="fixed", newline="\n", unset_variable=False,
         **parts):
    """atoms_in_list: atoms or values the user wrote; data_lost: True if the 2048 (or 1024) characters kept by CP2K lose data;
    unset_variable: True if CP2K has to stop (before and after the change) because a variable is not set"""
    folder = here / "inputs" / name
    folder.mkdir(parents=True, exist_ok=True)
    values = dict(head="", constraint=constraint, md="", external="", coordinates=COORDINATES, topology="", tail="",
                  edge="%.1f" % (EDGE * A))
    values.update(parts)
    text = TEMPLATE.format(**values)
    if values["coordinates"] == COORDINATES:
        files = dict(files or {}, **{"coordinates.inc": "\n".join(coordinate_lines) + "\n"})
    (folder / "run.inp").write_bytes(text.replace("\n", newline).encode())
    for file_name, content in (files or {}).items():
        (folder / file_name).write_text(content)
    longest = max(len(line) for file_text in [text] + list((files or {}).values()) for line in file_text.split("\n"))
    cases[name] = dict(what=what, atoms=atoms_in_list, data_lost=data_lost, measure=measure, longest_line=longest, unset_variable=unset_variable)


def numbers(n, first=1):
    return " ".join(str(i) for i in range(first, n + 1))


def list_line(length, keyword="LIST", unit="{}"):
    """Line of exactly `length` characters with the longest list 1 2 3 ... that fits; blanks after the keyword fill the rest"""
    n = 0
    size = len(keyword)
    while size + 1 + len(unit.format(n + 1)) <= length:
        n += 1
        size += 1 + len(unit.format(n))
    line = keyword + " " * (length - size) + "".join(" " + unit.format(i) for i in range(1, n + 1))
    assert len(line) == length
    return line, n


LENGTHS = (2040, 2047, 2048, 2049, 2696, 10000)
# 1. FIXED_ATOMS LIST on one line, on short lines and as a range
for length in LENGTHS:
    line, n = list_line(length)
    case(f"fixed_atoms_{length:05d}", f"FIXED_ATOMS LIST on one line of {length} characters", n, length > LIMIT, fixed_atoms(line))
    short = "\n".join("LIST " + numbers(min(n, i + 99), i) for i in range(1, n + 1, 100))
    case(f"fixed_atoms_{length:05d}_short_lines", "the same list on lines of 100 atoms", n, False, fixed_atoms(short))
    case(f"fixed_atoms_{length:05d}_range", f"the same list as 1..{n}", n, False, fixed_atoms(f"LIST 1..{n}"))

# 2. other keywords with lists
for length in LENGTHS:
    line, n = list_line(length, "ATOMS_LIST")
    case(f"external_potential_{length:05d}", f"EXTERNAL_POTENTIAL ATOMS_LIST, line of {length} characters", n, length > LIMIT,
         measure="external", external="  &EXTERNAL_POTENTIAL\n    FUNCTION 1.0+0.000001*X\n" + line + "\n  &END EXTERNAL_POTENTIAL\n")
    line, n = list_line(length)
    case(f"temperature_region_{length:05d}", f"THERMAL_REGION DEFINE_REGION LIST, line of {length} characters", n, length > LIMIT,
         measure="echo LIST", md="    &THERMAL_REGION\n      &DEFINE_REGION\n" + line
         + "\n        TEMPERATURE 300\n      &END DEFINE_REGION\n    &END THERMAL_REGION\n")
    line, n = list_line(length, "MOLNAME", "M{}")
    case(f"molecule_names_{length:05d}", f"FIXED_ATOMS MOLNAME (list of names), line of {length} characters", n, length > LIMIT,
         fixed_atoms(line), measure="echo MOLNAME")

# 3. long lines whose end is only a comment or blanks: nothing is lost
line, n = list_line(1500)
case("comment_after_list", "list of 1500 characters, then a comment of 3000 characters after !", n, False,
     fixed_atoms(line + " ! " + "comment " * 375))
case("comment_after_list_hash", "the same with #", n, False, fixed_atoms(line + " # " + "comment " * 375))
case("blanks_after_list", "list of 1500 characters, then 3000 blanks", n, False, fixed_atoms(line + " " * 3000))
case("tabs_after_list", "list of 1500 characters, then 3000 tabs", n, False, fixed_atoms(line + "\t" * 3000))
case("comment_line", "a comment line of 6000 characters before the list", n, False, fixed_atoms("# " + "comment " * 750 + "\n" + line))
line, n = list_line(2040)
case("comment_over_the_limit", "list of 2040 characters, comment from character 2042 on", n, False, fixed_atoms(line + " ! 1 2 3 4 5 6 7 8"))
line, n = list_line(2048)
case("comment_right_after_limit", "list of 2048 characters, ! is character 2049", n, False, fixed_atoms(line + "! 1 2 3 4 5 6 7 8"))
case("blank_then_comment", "list of 2048 characters, 5 blanks, comment", n, False, fixed_atoms(line + "     # 1 2 3 4 5 6 7 8"))

# 4. other places where the end is lost
line, n = list_line(2047)
case("blank_at_the_limit", "character 2048 is a blank, the list goes on at 2049", n + 5, True,
     fixed_atoms(line + " " + numbers(n + 5, n + 1)))
case("many_blanks_then_data", "1000 blanks from character 2048 on, then the list goes on", n + 5, True,
     fixed_atoms(line + " " * 1000 + numbers(n + 5, n + 1)))
case("comment_after_too_long_list", "list of 2696 characters and a comment", 700, True, fixed_atoms("LIST " + numbers(700) + " ! comment"))
names = 'MOLNAME "A!1"' + "".join(f" M{i}" for i in range(2, 601))
case("exclamation_mark_in_quotes", "names, the first one is \"A!1\" in quotes, 2800 characters", 600, True, fixed_atoms(names),
     measure="echo MOLNAME")

# 5. continuation lines
case("continuation", "700 atoms on 7 lines that end with a backslash", 700, False,
     fixed_atoms("LIST " + " \\\n     ".join(numbers(i + 99, i) for i in range(1, 700, 100))))
case("continuation_long_first_part", "first part of 2696 characters, second part after a backslash", 800, True,
     fixed_atoms("LIST " + numbers(700) + " \\\n" + numbers(800, 701)))
case("continuation_long_second_part", "second part longer than the limit", 1300, True,
     fixed_atoms("LIST " + numbers(100) + " \\\n" + numbers(1300, 101)))
line, n = list_line(2040)
case("continuation_beyond_limit", "the backslash is character 2050", n + 50, True,
     fixed_atoms(line + " " * 9 + "\\\n" + numbers(n + 50, n + 1)))

# 6. variables
parts = [numbers(200, 1), numbers(400, 201), numbers(600, 401), numbers(800, 601)]
sets = "".join(f"@SET PART{i} {p}\n" for i, p in enumerate(parts, 1))
case("variables_short_enough", "two variables, the line has 1500 characters with their values", 400, False,
     fixed_atoms("LIST ${PART1} ${PART2}"), head=sets)
case("variables_short_enough_dollar", "the same with $PART1 $PART2", 400, False, fixed_atoms("LIST $PART1 $PART2"), head=sets)
case("variables_beyond_limit", "four variables, the line has 3000 characters with their values", 800, True,
     fixed_atoms("LIST ${PART1} ${PART2} ${PART3} ${PART4}"), head=sets)
case("variables_beyond_limit_dollar", "the same with $PART1 ...", 800, True, fixed_atoms("LIST $PART1 $PART2 $PART3 $PART4"), head=sets)
case("variables_beyond_limit_in_comment", "the variables that do not fit are in the comment", 400, False,
     fixed_atoms("LIST ${PART1} ${PART2} ! ${PART3} ${PART4}"), head=sets)
case("variable_value_too_long", "@SET with a list of 1500 characters (limit of a variable: 1024)", 402, True, fixed_atoms("LIST ${ALL}"),
     head="@SET ALL " + numbers(402) + "\n")
case("variable_value_with_comment", "@SET with 700 characters and a comment of 600 characters", 200, False, fixed_atoms("LIST ${ALL}"),
     head="@SET ALL " + numbers(200) + " ! " + "comment " * 75 + "\n")

# 7. included files, skipped blocks, line ends
case("include_too_long", "the line of 2696 characters is in an included file", 700, True, fixed_atoms("@INCLUDE 'list.inc'"),
     files={"list.inc": "LIST " + numbers(700) + "\n"})
case("include_comment", "the included file has a list of 1500 characters and a long comment", 402, False, fixed_atoms("@INCLUDE 'list.inc'"),
     files={"list.inc": "LIST " + numbers(402) + " ! " + "comment " * 375 + "\n"})
case("skipped_by_if", "the line of 2696 characters is in an @IF block that is skipped", 100, False,
     fixed_atoms("LIST 1..100\n@IF 0\nLIST " + numbers(700) + "\n@ENDIF"))
line, n = list_line(2048)
case("windows_line_ends", "2048 characters, Windows line ends", n, False, fixed_atoms(line), newline="\r\n")
line, n = list_line(2696)
case("windows_line_ends_too_long", "2696 characters, Windows line ends", n, True, fixed_atoms(line), newline="\r\n")
case("last_line_without_line_end", "comment of 3000 characters as last line, no line end", 100, False, fixed_atoms("LIST 1..100"),
     tail="# " + "comment " * 375)

# 8. coordinates
line_comment = "comment " * 375
case("coordinates_with_comments", "coordinates in the input, every 100th line with a comment of 3000 characters", 100, False,
     fixed_atoms("LIST 1..100"), coordinates="    &COORD\n" + "\n".join(
         c + (" ! " + line_comment if i % 100 == 0 else "") for i, c in enumerate(coordinate_lines)) + "\n    &END COORD\n")
xyz = f"{len(atoms)}\n{{}}\n" + "\n".join(coordinate_lines) + "\n"
TOPOLOGY = "      COORD_FILE_FORMAT XYZ\n      COORD_FILE_NAME argon.xyz\n"
case("xyz_file", "coordinates in an xyz file", 100, False, fixed_atoms("LIST 1..100"), coordinates="", topology=TOPOLOGY,
     files={"argon.xyz": xyz.format("argon")})
case("xyz_file_long_comment", "xyz file, comment line of 5000 characters", 100, False, fixed_atoms("LIST 1..100"), coordinates="",
     topology=TOPOLOGY, files={"argon.xyz": xyz.format("property " * 555)})
case("xyz_file_long_atom_lines", "xyz file, every 100th atom line has 3000 characters of further text", 100, False,
     fixed_atoms("LIST 1..100"), coordinates="", topology=TOPOLOGY, files={"argon.xyz": f"{len(atoms)}\nargon\n" + "\n".join(
         c + (" " + "0.000000 " * 330 if i % 100 == 0 else "") for i, c in enumerate(coordinate_lines)) + "\n"})

# 9. a second input file read with EXT_RESTART
for tag, constraint_line, lost in (("", "LIST " + numbers(700), True), ("_short_lines", "LIST 1..700", False)):
    restart = TEMPLATE.format(head="", constraint=fixed_atoms(constraint_line), md="", external="", coordinates=COORDINATES, topology="", tail="",
                              edge="%.1f" % (EDGE * A))
    case("restart_file" + (tag or "_too_long"), "EXT_RESTART reads an input file " + ("with a list of 2696 characters" if lost else "without long lines"),
         700, lost, fixed_atoms("LIST 1..700"), head="&EXT_RESTART\n  RESTART_FILE_NAME previous.restart\n&END EXT_RESTART\n",
         files={"previous.restart": restart})

# 10. added after a review of the first version of the change
def text_after_set(length):
    """" ALL    1 2 3 ..." with exactly `length` characters"""
    n, size = 0, len(" ALL")
    while size + 1 + len(str(n + 1)) <= length:
        n += 1
        size += 1 + len(str(n))
    return " ALL" + " " * (length - size) + " " + numbers(n), n


for length in (2047, 2048, 2049):
    line, n = list_line(length)
    head = f"@SET A {numbers(200)}\n@SET B {numbers(400, 201)}\n@SET C {numbers(n, 401)}\n"
    blanks = line.index("1") - len("LIST")
    case(f"variables_line_{length:05d}", f"the line has {length} characters with the values of three variables", n, length > LIMIT,
         fixed_atoms("LIST" + " " * blanks + "${A} ${B} ${C}"), head=head)
for length in (1023, 1024, 1025):
    text, n = text_after_set(length)
    case(f"set_{length:05d}", f"{length} characters after @SET (limit 1024)", n, length > 1024, fixed_atoms("LIST ${ALL}"), head="@SET" + text + "\n")
line = "LIST ${X} !"
case("variable_at_the_limit_in_comment", "a variable in the comment that ends at character 2048 and is moved over the limit by the variable before it", 10,
     False, fixed_atoms(line + " " * (LIMIT - len(line) - 4) + "${X}"), head="@SET X 1..10\n")
long_name = "A" * 300
case("variables_too_long_for_a_moment", "the line is longer than the limit until the variable with the long name is replaced by its short value", 501, False,
     fixed_atoms("LIST " + numbers(400) + " ${PART} ${" + long_name + "}"), head=f"@SET PART {numbers(500, 401)}\n@SET {long_name} 501\n")
case("default_value_beyond_limit", "a variable that is not set and gets its default value beyond the limit", 700, True,
     fixed_atoms("LIST " + numbers(400) + " ${PART} ${NOT_SET-" + "661..700}"), head=f"@SET PART {numbers(660, 401)}\n")
case("last_line_too_long_without_line_end", "list of 2696 characters in an included file without a line end", 700, True, fixed_atoms("@INCLUDE 'list.inc'"),
     files={"list.inc": "LIST " + numbers(700)})
case("indented_line", "60 blanks before the list, 2751 characters", 700, True, fixed_atoms(" " * 60 + "LIST " + numbers(700)))
case("unset_variable_in_comment", "a variable that is not set in the comment: CP2K has to stop", 10, False,
     fixed_atoms("LIST ${X} ! ${NOT_SET}"), head="@SET X 1..10\n", unset_variable=True)
case("unset_variable_in_comment_beyond_1024", "the same, from character 1026 on", 10, False,
     fixed_atoms("LIST ${X} ! " + "x" * 1012 + " ${NOT_SET}"), head="@SET X 1..10\n")
case("variable_in_comment_cut", "the closing bracket of a variable in the comment is character 2049", 10, False,
     fixed_atoms("LIST ${X} !" + "x" * 2034 + "${X}"), head="@SET X 1..10\n")
case("variable_in_comment_cut_after_bracket", "${ of a variable in the comment are characters 2047 and 2048", 10, False,
     fixed_atoms("LIST ${X} !" + "x" * 2035 + "${X}"), head="@SET X 1..10\n")
for sign, reference in (("bracket", "${ALL}"), ("dollar", "$ALL")):
    case(f"variable_with_its_own_name_in_comment_{sign}", f"@SET ALL 1..10 ! {reference}: the variable is not set yet, CP2K has to stop", 10, False,
         fixed_atoms(f"LIST {reference}"), head=f"@SET ALL 1..10 ! {reference}\n", unset_variable=True)
case("comment_character_as_default_value", "the default value # of a variable is a comment character, the list goes on behind it", 350, False,
     fixed_atoms("  LIST ${A} ${B-#} " + numbers(350, 3)), head="@SET A 1\n@SET B 2\n")
line = "LIST 1..100"
case("limit_of_blanks_then_data", "blanks from character 12 to 4096, then one more atom", 101, True, fixed_atoms(line + " " * (2 * LIMIT - len(line)) + "101"))

(here / "inputs" / "cases.json").write_text(json.dumps(cases, indent=1))
(here / "inputs" / "cases.txt").write_text("".join(f"{name} {'echo' if c['measure'].startswith('echo') else 'run'}\n" for name, c in cases.items()))
print(len(cases), "cases,", sum(c["data_lost"] for c in cases.values()), "with lost data")
