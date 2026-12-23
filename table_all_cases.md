# All test cases

Every case was run with 1 and 2 MPI ranks; one entry means that both give the same.

- the current CP2K master: 52 of 90 cases right
- this pull request: 88 of 90 cases right
- the current CP2K master: 0 of 31 cases right in which data are beyond the limit
- this pull request: 30 of 31 cases right in which data are beyond the limit

| case | what | longest line in characters | data beyond the limit | the current CP2K master | this pull request |
|---|---|---|---|---|---|
| `fixed_atoms_02040` | FIXED_ATOMS LIST on one line of 2040 characters | 2040 | no | right | right |
| `fixed_atoms_02040_short_lines` | the same list on lines of 100 atoms | 404 | no | right | right |
| `fixed_atoms_02040_range` | the same list as 1..536 | 32 | no | right | right |
| `fixed_atoms_02047` | FIXED_ATOMS LIST on one line of 2047 characters | 2047 | no | right | right |
| `fixed_atoms_02047_short_lines` | the same list on lines of 100 atoms | 404 | no | right | right |
| `fixed_atoms_02047_range` | the same list as 1..537 | 32 | no | right | right |
| `fixed_atoms_02048` | FIXED_ATOMS LIST on one line of 2048 characters | 2048 | no | right | right |
| `fixed_atoms_02048_short_lines` | the same list on lines of 100 atoms | 404 | no | right | right |
| `fixed_atoms_02048_range` | the same list as 1..538 | 32 | no | right | right |
| `fixed_atoms_02049` | FIXED_ATOMS LIST on one line of 2049 characters | 2049 | yes | 1 of 538 not used | stops with the message |
| `fixed_atoms_02049_short_lines` | the same list on lines of 100 atoms | 404 | no | right | right |
| `fixed_atoms_02049_range` | the same list as 1..538 | 32 | no | right | right |
| `fixed_atoms_02696` | FIXED_ATOMS LIST on one line of 2696 characters | 2696 | yes | 162 of 700 not used | stops with the message |
| `fixed_atoms_02696_short_lines` | the same list on lines of 100 atoms | 404 | no | right | right |
| `fixed_atoms_02696_range` | the same list as 1..700 | 32 | no | right | right |
| `fixed_atoms_10000` | FIXED_ATOMS LIST on one line of 10000 characters | 10000 | yes | 1683 of 2220 not used | stops with the message |
| `fixed_atoms_10000_short_lines` | the same list on lines of 100 atoms | 504 | no | right | right |
| `fixed_atoms_10000_range` | the same list as 1..2220 | 32 | no | right | right |
| `external_potential_02040` | EXTERNAL_POTENTIAL ATOMS_LIST, line of 2040 characters | 2040 | no | right | right |
| `temperature_region_02040` | THERMAL_REGION DEFINE_REGION LIST, line of 2040 characters | 2040 | no | right | right |
| `molecule_names_02040` | FIXED_ATOMS MOLNAME (list of names), line of 2040 characters | 2040 | no | right | right |
| `external_potential_02047` | EXTERNAL_POTENTIAL ATOMS_LIST, line of 2047 characters | 2047 | no | right | right |
| `temperature_region_02047` | THERMAL_REGION DEFINE_REGION LIST, line of 2047 characters | 2047 | no | right | right |
| `molecule_names_02047` | FIXED_ATOMS MOLNAME (list of names), line of 2047 characters | 2047 | no | right | right |
| `external_potential_02048` | EXTERNAL_POTENTIAL ATOMS_LIST, line of 2048 characters | 2048 | no | right | right |
| `temperature_region_02048` | THERMAL_REGION DEFINE_REGION LIST, line of 2048 characters | 2048 | no | right | right |
| `molecule_names_02048` | FIXED_ATOMS MOLNAME (list of names), line of 2048 characters | 2048 | no | right | right |
| `external_potential_02049` | EXTERNAL_POTENTIAL ATOMS_LIST, line of 2049 characters | 2049 | yes | 1 of 536 not used | stops with the message |
| `temperature_region_02049` | THERMAL_REGION DEFINE_REGION LIST, line of 2049 characters | 2049 | yes | 1 of 538 not used | stops with the message |
| `molecule_names_02049` | FIXED_ATOMS MOLNAME (list of names), line of 2049 characters | 2049 | yes | 1 of 430 not used | stops with the message |
| `external_potential_02696` | EXTERNAL_POTENTIAL ATOMS_LIST, line of 2696 characters | 2696 | yes | 162 of 698 not used | stops with the message |
| `temperature_region_02696` | THERMAL_REGION DEFINE_REGION LIST, line of 2696 characters | 2696 | yes | 162 of 700 not used | stops with the message |
| `molecule_names_02696` | FIXED_ATOMS MOLNAME (list of names), line of 2696 characters | 2696 | yes | 130 of 559 not used | stops with the message |
| `external_potential_10000` | EXTERNAL_POTENTIAL ATOMS_LIST, line of 10000 characters | 10000 | yes | 1683 of 2219 not used | stops with the message |
| `temperature_region_10000` | THERMAL_REGION DEFINE_REGION LIST, line of 10000 characters | 10000 | yes | 1683 of 2220 not used | stops with the message |
| `molecule_names_10000` | FIXED_ATOMS MOLNAME (list of names), line of 10000 characters | 10000 | yes | 1421 of 1850 not used | stops with the message |
| `comment_after_list` | list of 1500 characters, then a comment of 3000 characters after ! | 4503 | no | right | right |
| `comment_after_list_hash` | the same with # | 4503 | no | right | right |
| `blanks_after_list` | list of 1500 characters, then 3000 blanks | 4500 | no | right | right |
| `tabs_after_list` | list of 1500 characters, then 3000 tabs | 4500 | no | right | right |
| `comment_line` | a comment line of 6000 characters before the list | 6002 | no | right | right |
| `comment_over_the_limit` | list of 2040 characters, comment from character 2042 on | 2058 | no | right | right |
| `comment_right_after_limit` | list of 2048 characters, ! is character 2049 | 2065 | no | right | right |
| `blank_then_comment` | list of 2048 characters, 5 blanks, comment | 2070 | no | right | right |
| `blank_at_the_limit` | character 2048 is a blank, the list goes on at 2049 | 2067 | yes | 5 of 542 not used | stops with the message |
| `many_blanks_then_data` | 1000 blanks from character 2048 on, then the list goes on | 3066 | yes | 5 of 542 not used | stops with the message |
| `comment_after_too_long_list` | list of 2696 characters and a comment | 2706 | yes | 162 of 700 not used | stops with the message |
| `exclamation_mark_in_quotes` | names, the first one is "A!1" in quotes, 2800 characters | 2902 | yes | 171 of 600 not used | stops with the message |
| `continuation` | 700 atoms on 7 lines that end with a backslash | 406 | no | right | right |
| `continuation_long_first_part` | first part of 2696 characters, second part after a backslash | 2698 | yes | stops with another message | stops with the message |
| `continuation_long_second_part` | second part longer than the limit | 5100 | yes | 688 of 1300 not used | stops with the message |
| `continuation_beyond_limit` | the backslash is character 2050 | 2050 | yes | stops with another message | stops with the message |
| `variables_short_enough` | two variables, the line has 1500 characters with their values | 810 | no | 118 of 400 not used | right |
| `variables_short_enough_dollar` | the same with $PART1 $PART2 | 810 | no | 118 of 400 not used | right |
| `variables_beyond_limit` | four variables, the line has 3000 characters with their values | 810 | yes | 518 of 800 not used | stops with the message |
| `variables_beyond_limit_dollar` | the same with $PART1 ... | 810 | yes | 518 of 800 not used | stops with the message |
| `variables_beyond_limit_in_comment` | the variables that do not fit are in the comment | 810 | no | 118 of 400 not used | right |
| `variable_value_too_long` | @SET with a list of 1500 characters (limit of a variable: 1024) | 1508 | yes | 120 of 402 not used | stops with the message |
| `variable_value_with_comment` | @SET with 700 characters and a comment of 600 characters | 1303 | no | right | right |
| `include_too_long` | the line of 2696 characters is in an included file | 2696 | yes | 162 of 700 not used | stops with the message |
| `include_comment` | the included file has a list of 1500 characters and a long comment | 4507 | no | right | right |
| `skipped_by_if` | the line of 2696 characters is in an @IF block that is skipped | 2696 | no | right | right |
| `windows_line_ends` | 2048 characters, Windows line ends | 2048 | no | right | right |
| `windows_line_ends_too_long` | 2696 characters, Windows line ends | 2696 | yes | 162 of 700 not used | stops with the message |
| `last_line_without_line_end` | comment of 3000 characters as last line, no line end | 3002 | no | right | right |
| `coordinates_with_comments` | coordinates in the input, every 100th line with a comment of 3000 characters | 3035 | no | right | right |
| `xyz_file` | coordinates in an xyz file | 32 | no | right | right |
| `xyz_file_long_comment` | xyz file, comment line of 5000 characters | 4995 | no | right | right |
| `xyz_file_long_atom_lines` | xyz file, every 100th atom line has 3000 characters of further text | 3003 | no | right | right |
| `restart_file_too_long` | EXT_RESTART reads an input file with a list of 2696 characters | 2696 | yes | 162 of 700 not used | stops with the message |
| `restart_file_short_lines` | EXT_RESTART reads an input file without long lines | 36 | no | right | right |
| `variables_line_02047` | the line has 2047 characters with the values of three variables | 806 | no | 256 of 537 not used | right |
| `variables_line_02048` | the line has 2048 characters with the values of three variables | 806 | no | 256 of 538 not used | right |
| `variables_line_02049` | the line has 2049 characters with the values of three variables | 806 | yes | 257 of 538 not used | stops with the message |
| `set_01023` | 1023 characters after @SET (limit 1024) | 1027 | no | right | right |
| `set_01024` | 1024 characters after @SET (limit 1024) | 1028 | no | right | right |
| `set_01025` | 1025 characters after @SET (limit 1024) | 1029 | yes | 1 of 282 not used | stops with the message |
| `variable_at_the_limit_in_comment` | a variable in the comment that ends at character 2048 and is moved over the limit by the variable before it | 2048 | no | right | right |
| `variables_too_long_for_a_moment` | the line is longer than the limit until the variable with the long name is replaced by its short value | 1808 | no | 219 of 501 not used | right |
| `default_value_beyond_limit` | a variable that is not set and gets its default value beyond the limit | 1524 | yes | 418 of 700 not used | stops with the message |
| `last_line_too_long_without_line_end` | list of 2696 characters in an included file without a line end | 2696 | yes | 162 of 700 not used | stops with the message |
| `indented_line` | 60 blanks before the list, 2751 characters | 2756 | yes | 177 of 700 not used | stops with the message |
| `unset_variable_in_comment` | a variable that is not set in the comment: CP2K has to stop | 32 | no | stops: variable not defined | stops: variable not defined |
| `unset_variable_in_comment_beyond_1024` | the same, from character 1026 on | 1035 | no | right | right |
| `variable_in_comment_cut` | the closing bracket of a variable in the comment is character 2049 | 2049 | no | right | right |
| `variable_in_comment_cut_after_bracket` | ${ of a variable in the comment are characters 2047 and 2048 | 2050 | no | right | right |
| `variable_with_its_own_name_in_comment_bracket` | @SET ALL 1..10 ! ${ALL}: the variable is not set yet, CP2K has to stop | 32 | no | stops: variable not defined | stops: variable not defined |
| `variable_with_its_own_name_in_comment_dollar` | @SET ALL 1..10 ! $ALL: the variable is not set yet, CP2K has to stop | 32 | no | stops: variable not defined | stops: variable not defined |
| `comment_character_as_default_value` | the default value # of a variable is a comment character, the list goes on behind it | 1306 | no | 70 of 350 not used | 70 of 350 not used |
| `limit_of_blanks_then_data` | blanks from character 12 to 4096, then one more atom | 4099 | yes | 1 of 101 not used | 1 of 101 not used |
