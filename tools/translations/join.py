"""Pair numbered Vietnamese lines (`N|bản dịch`, N = line number in source.txt) with their English sentences.

python3 tools/translations/join.py <numbered.txt> <out.tsv>
"""
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
src = [l.split("\t", 1)[1] for l in (here / "source.txt").read_text(encoding="utf-8").splitlines()]
rows, bad = [], []
for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    if not line.strip():
        continue
    n, vi = line.split("|", 1)
    rows.append(f"{src[int(n) - 1]}\t{vi.strip()}")
out = Path(sys.argv[2])
with out.open("a", encoding="utf-8") as f:
    f.write("".join(r + "\n" for r in rows))
print(len(rows), "rows ->", out)
