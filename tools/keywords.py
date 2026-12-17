"""Parse knowledge/keywords.md: the words in each question that decide the answer.

Format:
    ## Q12
    - highest possible IOPS :: why this phrase points to the answer (mini Markdown)

The phrase must appear in the question text: the stem, an answer option or a
Hotspot/Yes-No statement (case-insensitive, any whitespace). The app highlights
it there; the note is shown once the answer is revealed.
"""
import re
from pathlib import Path


def load_keywords(path: Path) -> dict:
    out, cur = {}, None
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        m = re.match(r"^## Q(\d+)\s*$", line)
        if m:
            cur = int(m.group(1))
            if cur in out:
                raise ValueError(f"{path.name}:{n}: Q{cur} listed twice")
            out[cur] = []
            continue
        if line.startswith("- "):
            if cur is None or "::" not in line:
                raise ValueError(f"{path.name}:{n}: expected '- phrase :: note' under a '## Qnn' heading")
            phrase, note = (s.strip() for s in line[2:].split("::", 1))
            out[cur].append([phrase, note])
    return out


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).lower()


def missing(q: dict, kws: list) -> list:
    """Phrases that cannot be highlighted because the question text does not contain them."""
    parts = [b for b in q["stem"] if isinstance(b, str)] + [o["text"] for o in q.get("options") or []]
    parts += [it.get("label", "") for it in (q.get("ix") or {}).get("items", [])]
    text = norm(" ".join(parts))
    return [p for p, _ in kws if norm(p) not in text]
