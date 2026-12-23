#!/usr/bin/env python3
"""Replace the cluster account name and every path below /scratch in all files of this folder by "user" and "/scratch/...".

Usage: python3 neutral_paths.py <account name>
CP2K prints both in the header and at the end of every output; nothing else is changed. Files compressed with xz are unpacked, changed
and packed again.
"""
import lzma
import pathlib
import re
import sys

account = sys.argv[1].encode()
# CP2K breaks long paths: the rest follows on the next lines, indented and without any other text
scratch_path = re.compile(rb"/scratch/\S+(?:\n(?: CP2K\|)? {20,}\S+(?=\n))*")
changed = 0
for path in sorted(pathlib.Path(__file__).resolve().parent.rglob("*")):
    if not path.is_file() or ".git" in path.parts or path.suffix in (".py", ".md"):
        continue
    packed = path.suffix == ".xz"
    old = lzma.decompress(path.read_bytes()) if packed else path.read_bytes()
    new = scratch_path.sub(b"/scratch/...", old).replace(account, b"user")
    if new != old:
        path.write_bytes(lzma.compress(new) if packed else new)
        changed += 1
print(changed, "files changed")
