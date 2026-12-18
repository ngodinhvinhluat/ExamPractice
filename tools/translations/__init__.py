"""Vietnamese translations of question sentences.

Each `*.tsv` file holds lines `English sentence<TAB>Vietnamese translation`. Keys are the sentences
the build splits question stems, options and answer-area labels into (see `split_sentences`), so
the web page can look each one up. `source.txt` lists every sentence that still needs one.
"""
import re
from pathlib import Path

SPLIT = re.compile(r"(?<=[.?!:])\s+(?=[A-Z✑•*])")


def split_sentences(text: str):
    for line in text.split("\n"):
        for s in SPLIT.split(line):
            s = s.strip()
            if s:
                yield s


def load_vi(folder: Path) -> dict:
    out = {}
    for f in sorted(folder.glob("*.tsv")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if "\t" in line:
                en, vi = line.split("\t", 1)
                if en.strip() and vi.strip():
                    out[en.strip()] = vi.strip()
    return out
