"""Vietnamese worked solutions, one sNN.py file per batch of questions.

Each file calls X(id, text, refs, warn=None, ans=None):
  text  paragraphs separated by a blank line; supports **bold**, `code` and "- " / "1. " list lines
  refs  keys of _refs.R (Microsoft Learn URLs)
  warn  note shown when the source dump's answer looks wrong or doubtful
  ans   corrected answer list for MCQ/MULTI/YESNO (the web grades with it)
Interactive (Hotspot/Drag-drop) corrections are made directly in interactive_src.py.
"""
from pathlib import Path

from ._refs import R


def load_solutions():
    sol = {}

    def X(i, text, refs=(), warn=None, ans=None):
        assert i not in sol, f"duplicate solution {i}"
        for k in refs:
            assert k in R, f"Q{i}: unknown ref {k}"
        sol[i] = {"text": text.strip(), "refs": list(dict.fromkeys(R[k] for k in refs)), "keys": list(refs), "warn": warn, "ans": ans}

    for f in sorted(Path(__file__).parent.glob("s[0-9]*.py")):
        exec(compile(f.read_text(encoding="utf-8"), str(f), "exec"), {"X": X})
    return sol
