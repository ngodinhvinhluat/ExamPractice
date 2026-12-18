"""List the sentences that still need a Vietnamese translation: python3 tools/translations/make_source.py"""
import json, re, sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from translations import load_vi, split_sentences  # noqa: E402

s = (here.parent.parent / "data" / "questions.js").read_text(encoding="utf-8")
qs = json.loads(s[s.index("=") + 1: s.rstrip().rindex(";")])["questions"]


def worth(t):
    return len(t.split()) >= 2 and re.search(r"[a-z]{2}", t)


seen, out = set(), []
def add(t, qid):
    t = t.strip()
    if t and t not in seen and worth(t):
        seen.add(t); out.append((qid, t))

for q in qs:
    for b in q["stem"]:
        if isinstance(b, str):
            for x in split_sentences(b): add(x, q["id"])
    for o in q["options"]:
        for x in split_sentences(o["text"]): add(x, q["id"])
    ix = q.get("ix") or {}
    for it in ix.get("items", []): add(it.get("label", ""), q["id"])
    for p in ix.get("pool", []): add(p, q["id"])
    if ix.get("kind") == "pick":
        for p in ix.get("options", []): add(p, q["id"])

have = load_vi(here)
todo = [(i, t) for i, t in out if t not in have]
(here / "source.txt").write_text("".join(f"Q{i}\t{t}\n" for i, t in todo), encoding="utf-8")
print(len(out), "sentences,", len(todo), "untranslated")
