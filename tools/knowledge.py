"""Study notes in knowledge/*.md -> HTML for the "Kiến thức" view.

Each note starts with "# Title" and "<!-- refs: key key ... -->". The keys are
_refs.R keys; a question belongs to a topic when its solution cites one of them,
or when the note mentions it as "Q55". Supported Markdown: ## / ### headings,
pipe tables, "- " and "1. " lists (nested by indent), "> " tips, ``` fences,
**bold**, *italic*, `code`, ![caption](diagrams/x.svg) figures (inlined SVG)
and <!-- widget: name --> placeholders rendered by js/app.js.

Quick checks ("Kiểm tra nhanh") sit between <!-- quiz --> and <!-- /quiz -->:
"? question", then "- wrong" / "+ correct" options, then "= explanation".
"@ 33" after a question tags it as taken from exam question Q33. A block opened
with <!-- quiz: de --> is titled "Luyện tập từ đề" instead of "Kiểm tra nhanh".
Flashcards live in knowledge/cards.md: "## topic-id" headings, "- front :: back".
"""
import hashlib
import html
import re
from pathlib import Path

QREF = re.compile(r"\bQ(\d{1,3})\b")


def inline(t: str, qlinks: bool = True) -> str:
    # Code spans become placeholders first, so **bold** may wrap `code`.
    codes, parts = [], []
    for i, seg in enumerate(re.split(r"(`[^`]+`)", t)):
        if i % 2:
            codes.append(f"<code>{html.escape(seg[1:-1])}</code>")
            parts.append(f"\x00{len(codes) - 1}\x00")
        else:
            parts.append(html.escape(seg, quote=False))
    s = "".join(parts)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(^|[^*\w])\*([^*\s][^*]*?)\*(?!\w)", r"\1<em>\2</em>", s)
    if qlinks:
        s = QREF.sub(lambda m: f'<a href="#" class="qlink" data-q="{m.group(1)}">Q{m.group(1)}</a>', s)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], s)


LI = re.compile(r"^(\s*)(-|\d+\.)\s+(.*)$")


def render_list(lines):
    """lines: list of raw lines making one list block (possibly nested)."""
    items = []  # (indent, kind, text)
    for ln in lines:
        m = LI.match(ln)
        if m:
            items.append([len(m.group(1)), "ul" if m.group(2) == "-" else "ol", m.group(3)])
        elif items:
            items[-1][2] += " " + ln.strip()

    def build(i, base):
        kind = items[i][1]
        out = [f"<{kind}>"]
        while i < len(items) and items[i][0] >= base:
            ind, k, text = items[i]
            if ind > base:
                sub, i = build(i, ind)
                out[-1] = out[-1].replace("</li>", sub + "</li>")
                continue
            out.append(f"<li>{inline(text)}</li>")
            i += 1
        out.append(f"</{kind}>")
        return "".join(out), i

    html_out, i = [], 0
    while i < len(items):
        s, i = build(i, items[i][0])
        html_out.append(s)
    return "".join(html_out)


FIG = re.compile(r"^!\[(.*)\]\((diagrams/[\w-]+\.svg)\)\s*$")
WIDGET = re.compile(r"^<!--\s*widget:\s*([\w-]+)\s*-->\s*$")
WIDGETS = {"vmcalc", "lbsim", "scaleplan", "fslogix", "rbac", "license"}
QUIZ_END = re.compile(r"^<!--\s*/quiz\s*-->\s*$")
QUIZ = re.compile(r"^<!--\s*quiz(?::\s*(\w+))?\s*-->\s*$")


def hid(text: str) -> str:
    return hashlib.md5(text.strip().encode("utf-8")).hexdigest()[:8]


def render_quiz(lines, tid, kind=None):
    items, cur = [], None
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        tag, text = ln[0], ln[1:].strip()
        if tag == "?":
            cur = {"q": text, "o": [], "e": ""}
            items.append(cur)
        elif tag in "+-":
            cur["o"].append((tag == "+", text))
        elif tag == "@":
            assert text.isdigit(), f"{tid}: bad source {ln!r}"
            cur["src"] = int(text)
        elif tag == "=":
            cur["e"] = (cur["e"] + " " + text).strip()
        else:
            raise ValueError(f"{tid}: bad quiz line {ln!r}")
    out = []
    for it in items:
        assert len(it["o"]) >= 2 and sum(ok for ok, _ in it["o"]) == 1 and it["e"], f"{tid}: quiz needs 2+ options, one +, and = : {it['q']}"
        opts = "".join(f'<button class="qz-opt" data-ok="{int(ok)}">{inline(t)}</button>' for ok, t in it["o"])
        src = f'<p class="qz-src">Từ đề <a href="#" class="qlink" data-q="{it["src"]}">Q{it["src"]}</a></p>' if "src" in it else ""
        out.append(f'<div class="qz-item" data-id="{tid}-{hid(it["q"])}">{src}<p class="qz-q">{inline(it["q"])}</p><div class="qz-opts">{opts}</div><div class="qz-exp" hidden>{inline(it["e"])}</div></div>')
    head = "📝 Luyện tập từ đề" if kind == "de" else "✔ Kiểm tra nhanh"
    return f'<div class="kn-quiz{" kn-quiz-de" if kind == "de" else ""}"><div class="qz-head">{head} <span class="small muted">{len(items)} câu</span></div>{"".join(out)}</div>', len(items)


def figure(folder: Path, caption: str, src: str) -> str:
    svg = (folder / src).read_text(encoding="utf-8").strip()
    assert svg.startswith("<svg"), src
    return f'<figure class="kn-fig"><div class="fig-scroll">{svg}</div><figcaption>{inline(caption)}</figcaption></figure>'


def render(md: str, folder: Path = Path("."), tid: str = ""):
    lines = md.split("\n")
    out, toc, i, n, nq = [], [], 0, 0, 0
    title = ""
    while i < len(lines):
        ln = lines[i]
        if m := FIG.match(ln):
            out.append(figure(folder, m.group(1), m.group(2)))
            i += 1
        elif m := QUIZ.match(ln):
            assert m.group(1) in (None, "de"), m.group(1)
            j = i + 1
            while not QUIZ_END.match(lines[j]):
                j += 1
            h, k = render_quiz(lines[i + 1:j], tid, m.group(1))
            out.append(h)
            nq += k
            i = j + 1
        elif m := WIDGET.match(ln):
            assert m.group(1) in WIDGETS, m.group(1)
            out.append(f'<div class="kn-widget" data-widget="{m.group(1)}"></div>')
            i += 1
        elif ln.startswith("<!--") or not ln.strip():
            i += 1
        elif ln.startswith("# "):
            title = ln[2:].strip()
            i += 1
        elif ln.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            out.append("<pre><code>" + html.escape("\n".join(lines[i + 1:j])) + "</code></pre>")
            i = j + 1
        elif m := re.match(r"^(#{2,3})\s+(.*)$", ln):
            lvl = len(m.group(1))
            if lvl == 2:
                n += 1
                toc.append({"id": f"s{n}", "t": m.group(2).strip()})
                out.append(f'<h2 id="s{n}">{inline(m.group(2))}</h2>')
            else:
                out.append(f"<h3>{inline(m.group(2))}</h3>")
            i += 1
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
            head, body = cells[0], [r for r in cells[1:] if not all(re.fullmatch(r":?-+:?", c) for c in r)]
            t = "<thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
            t += "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
            out.append(f'<div class="tbl-wrap"><table>{t}</tbody></table></div>')
        elif ln.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i][1:].strip())
                i += 1
            out.append(f'<div class="tip">{inline(" ".join(buf))}</div>')
        elif LI.match(ln):
            buf = []
            while i < len(lines) and (LI.match(lines[i]) or (buf and lines[i].startswith("  ") and lines[i].strip())):
                buf.append(lines[i])
                i += 1
            out.append(render_list(buf))
        else:
            buf = []
            while i < len(lines) and lines[i].strip() and not re.match(r"^(#|\||>|```|!\[|<!--)", lines[i]) and not LI.match(lines[i]):
                buf.append(lines[i])
                i += 1
            out.append("<p>" + "<br>".join(inline(b) for b in buf) + "</p>")
    return title, toc, "".join(out), nq


def load_knowledge(folder: Path, sol_keys: dict, all_ids: set, valid_refs: set):
    """sol_keys: {qid: [ref keys]}. Returns (topics list, {qid: [topic ids]})."""
    topics, q_topics = [], {}
    for f in sorted(folder.glob("[0-9]*.md")):
        md = f.read_text(encoding="utf-8")
        m = re.search(r"<!--\s*refs:\s*(.*?)-->", md)
        keys = m.group(1).split() if m else []
        for k in keys:
            assert k in valid_refs, f"{f.name}: unknown ref {k}"
        tid = f.stem.split("-", 1)[1]
        title, toc, body, nq = render(md, folder, tid)
        mentioned = {int(x) for x in QREF.findall(md)}
        assert mentioned <= all_ids, f"{f.name}: unknown question {sorted(mentioned - all_ids)}"
        by_ref = {q for q, ks in sol_keys.items() if set(ks) & set(keys)}
        qids = sorted(mentioned | by_ref)
        for q in qids:
            q_topics.setdefault(q, []).append(tid)
        topics.append({"id": tid, "title": title, "toc": toc, "html": body, "qids": qids, "nquiz": nq})
    # A question that needs several notes is practised only in the note studied last
    # (notes are read in file order), so its list never asks about a later note.
    # q_topics keeps every related note for the side panel.
    for t in topics:
        t["qids"] = [q for q in t["qids"] if q_topics[q][-1] == t["id"]]
    return topics, q_topics


def load_cards(path: Path, topic_ids: set):
    """cards.md -> [{id, t, f, b}] with f/b rendered as inline HTML."""
    cards, tid, seen = [], None, set()
    for ln in path.read_text(encoding="utf-8").split("\n"):
        if ln.startswith("## "):
            tid = ln[3:].strip()
            assert tid in topic_ids, f"cards.md: unknown topic {tid}"
        elif ln.startswith("- "):
            front, sep, back = ln[2:].partition(" :: ")
            assert sep and tid, f"cards.md: bad line {ln!r}"
            cid = hid(front)
            assert cid not in seen, f"cards.md: duplicate {front!r}"
            seen.add(cid)
            cards.append({"id": cid, "t": tid, "f": inline(front, False), "b": inline(back.strip(), False)})
    return cards
