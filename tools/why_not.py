"""Parse knowledge/why-not.md: why each wrong choice of a question is wrong.

Format:
    ## Q12
    - A :: reason                      wrong option of a multiple-choice question
    - [1] Tablet only :: reason        wrong choice in dropdown box 1 (boxes count from 1)
    - [+] Create a snapshot. :: reason item that belongs in no slot (drag, order, pick)

Reasons use the mini Markdown of the solutions. The build fails when a wrong
choice has no reason, or when a reason names a right or unknown choice.
Yes/No questions and Yes/No statements are left out: their solution text
already explains both sides.

load_why() returns {qid: [[key, reason], ...]} with the keys that app.js uses
for wrong picks: "A", "0|text" for a box, "|text" for an unused item.
"""
import re
from pathlib import Path


def load_why(path: Path) -> dict:
    out, cur = {}, None
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        m = re.match(r"^## Q(\d+)\s*$", line)
        if m:
            cur = int(m.group(1))
            if cur in out:
                raise ValueError(f"{path.name}:{n}: Q{cur} listed twice")
            out[cur] = []
        elif line.startswith("- "):
            if cur is None or " :: " not in line:
                raise ValueError(f"{path.name}:{n}: expected '- choice :: reason' under a '## Qnn' heading")
            choice, reason = (s.strip() for s in line[2:].split(" :: ", 1))
            m = re.match(r"^\[(\d+|\+)\]\s+(.+)$", choice)
            key = choice if not m else "|" + m[2] if m[1] == "+" else f"{int(m[1]) - 1}|{m[2]}"
            out[cur].append([key, reason])
    return out


def wrong_choices(q: dict) -> list:
    """Keys of every wrong choice that needs a reason, in display order."""
    ix = q.get("ix")
    if not ix:
        return [] if q["type"] == "YESNO" else [o["key"] for o in q["options"] if o["key"] not in q["answer"]]
    if ix["kind"] == "select":
        return [f"{i}|{o}" for i, it in enumerate(ix["items"]) for o in it["options"] if o != it["answer"]]
    if ix["kind"] == "yesno":
        return []
    used = [it["answer"] for it in ix["items"]] if ix["kind"] == "drag" else ix["answer"]
    return ["|" + o for o in (ix["options"] if ix["kind"] == "pick" else ix["pool"]) if o not in used]


def check(q: dict, why: list) -> list:
    """Problems of one question: choices without a reason, repeated or unknown keys."""
    want, have = wrong_choices(q), [k for k, _ in why]
    return [f"no reason for {k!r}" for k in want if k not in have] \
        + [f"not a wrong choice: {k!r}" for k in have if k not in want] \
        + [f"listed twice: {k!r}" for k in set(have) if have.count(k) > 1]
