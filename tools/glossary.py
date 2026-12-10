"""Parse knowledge/glossary.md and attach example sentences from the question bank.

Line format: `- term = alt = ... | Vietnamese meaning | note`. A leading `~` marks a basic
word: listed on the Từ vựng page but not underlined in questions.
"""
import re
from pathlib import Path


def _inflect(word: str) -> set:
    w = word.lower()
    out = {w}
    if not re.fullmatch(r"[a-z]+", w) or len(w) < 3:
        return out
    if re.search(r"(s|x|z|ch|sh)$", w):
        out.add(w + "es")
    elif re.search(r"[^aeiou]y$", w):
        out |= {w[:-1] + "ies", w[:-1] + "ied"}
    else:
        out.add(w + "s")
    if w.endswith("e"):
        out |= {w + "d", w[:-1] + "ing"}
    elif not re.search(r"[^aeiou]y$", w):
        out |= {w + "ed", w + "ing"}
    return out


def _forms(term: str) -> set:
    words = term.split(" ")
    return {" ".join([f] + words[1:]) for f in _inflect(words[0])}


def _sentences(q):
    for b in q.get("stem", []):
        if isinstance(b, str):
            for line in b.split("\n"):
                for s in re.split(r"(?<=[.?!])\s+", line):
                    if s.strip():
                        yield s.strip()


def _texts(q):
    yield from _sentences(q)
    for o in q.get("options", []):
        yield o["text"]
    ix = q.get("ix") or {}
    for it in ix.get("items", []):
        yield it.get("label", "")
        yield from it.get("options", [])
    yield from ix.get("options", [])
    yield from ix.get("pool", [])


def load_glossary(path: Path, questions):
    entries, cat = [], None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            cat = line[3:].strip()
            continue
        if not line.startswith("- ") or cat is None:
            continue
        parts = [p.strip() for p in line[2:].split("|")]
        names = [n.strip() for n in parts[0].split("=")]
        basic = names[0].startswith("~")
        names[0] = names[0].lstrip("~").strip()
        entries.append({"t": names[0], "alt": names[1:], "vi": parts[1], "note": parts[2] if len(parts) > 2 else "", "cat": cat, "basic": basic})

    # forms: explicit names win over generated inflections; earlier entries win ties
    owner = {}
    for i, e in enumerate(entries):
        for n in [e["t"]] + e["alt"]:
            owner.setdefault(n.lower(), i)
    for i, e in enumerate(entries):
        for n in [e["t"]] + e["alt"]:
            for f in _forms(n):
                owner.setdefault(f, i)
    for e in entries:
        e["forms"] = []
    for f, i in owner.items():
        entries[i]["forms"].append(f)

    # keep only forms that occur in the questions (plus the headword)
    corpus = "\n".join(t for q in questions for t in _texts(q)).lower()
    for e in entries:
        e["forms"] = [f for f in e["forms"] if f == e["t"].lower() or re.search(r"(?<![\w-])" + re.escape(f) + r"(?![\w-])", corpus)]

    # count questions and pick an example sentence for each entry
    rx = {i: re.compile(r"(?<![\w-])(" + "|".join(re.escape(f) for f in sorted(e["forms"], key=len, reverse=True)) + r")(?![\w-])", re.I) for i, e in enumerate(entries)}
    for i, e in enumerate(entries):
        best, n = None, 0
        for q in questions:
            hit = False
            for s in _texts(q):
                if rx[i].search(s):
                    hit = True
                    break
            if not hit:
                continue
            n += 1
            for s in _sentences(q):
                m = rx[i].search(s)
                if m and not re.search(r"[|]|https?:", s):
                    s = s.lstrip("•*✑- ").strip()
                    words = len(s.split())
                    score = abs(words - 16) + (100 if words < 5 or words > 40 else 0) + (30 if re.search(r"•| \* ", s) else 0)
                    if best is None or score < best[0]:
                        best = (score, s, q["id"])
        e["n"] = n
        if best:
            e["ex"], e["q"] = best[1], best[2]
        if not e["note"]:
            del e["note"]
        if not e["alt"]:
            del e["alt"]
        if not e["basic"]:
            del e["basic"]
    return entries
