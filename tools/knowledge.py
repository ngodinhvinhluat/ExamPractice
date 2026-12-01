"""Study notes in knowledge/*.md -> HTML for the "Kiến thức" view.

Each note starts with "# Title" and "<!-- refs: key key ... -->". The keys are
_refs.R keys; a question belongs to a topic when its solution cites one of them,
or when the note mentions it as "Q55". Supported Markdown: ## / ### headings,
pipe tables, "- " and "1. " lists (nested by indent), "> " tips, ``` fences,
**bold**, *italic*, `code`, ![caption](diagrams/x.svg) figures (inlined SVG)
and <!-- widget: name --> placeholders rendered by js/app.js.
"""
import html
import re
from pathlib import Path

QREF = re.compile(r"\bQ(\d{1,3})\b")


def inline(t: str) -> str:
    out = []
    for i, seg in enumerate(re.split(r"(`[^`]+`)", t)):
        if i % 2:
            out.append(f"<code>{html.escape(seg[1:-1])}</code>")
            continue
        s = html.escape(seg, quote=False)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"(^|[^*\w])\*([^*\s][^*]*?)\*(?!\w)", r"\1<em>\2</em>", s)
        s = QREF.sub(lambda m: f'<a href="#" class="qlink" data-q="{m.group(1)}">Q{m.group(1)}</a>', s)
        out.append(s)
    return "".join(out)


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
WIDGETS = {"vmcalc", "lbsim"}


def figure(folder: Path, caption: str, src: str) -> str:
    svg = (folder / src).read_text(encoding="utf-8").strip()
    assert svg.startswith("<svg"), src
    return f'<figure class="kn-fig"><div class="fig-scroll">{svg}</div><figcaption>{inline(caption)}</figcaption></figure>'


def render(md: str, folder: Path = Path(".")):
    lines = md.split("\n")
    out, toc, i, n = [], [], 0, 0
    title = ""
    while i < len(lines):
        ln = lines[i]
        if m := FIG.match(ln):
            out.append(figure(folder, m.group(1), m.group(2)))
            i += 1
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
    return title, toc, "".join(out)


def load_knowledge(folder: Path, sol_keys: dict, all_ids: set, valid_refs: set):
    """sol_keys: {qid: [ref keys]}. Returns (topics list, {qid: [topic ids]})."""
    topics, q_topics = [], {}
    for f in sorted(folder.glob("[0-9]*.md")):
        md = f.read_text(encoding="utf-8")
        m = re.search(r"<!--\s*refs:\s*(.*?)-->", md)
        keys = m.group(1).split() if m else []
        for k in keys:
            assert k in valid_refs, f"{f.name}: unknown ref {k}"
        title, toc, body = render(md, folder)
        tid = f.stem.split("-", 1)[1]
        mentioned = {int(x) for x in QREF.findall(md)}
        assert mentioned <= all_ids, f"{f.name}: unknown question {sorted(mentioned - all_ids)}"
        by_ref = {q for q, ks in sol_keys.items() if set(ks) & set(keys)}
        qids = sorted(mentioned | by_ref)
        for q in qids:
            q_topics.setdefault(q, []).append(tid)
        topics.append({"id": tid, "title": title, "toc": toc, "html": body, "qids": qids})
    return topics, q_topics
