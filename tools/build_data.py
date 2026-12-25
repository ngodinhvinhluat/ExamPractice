#!/usr/bin/env python3
"""Build data/questions.js from the AZ-140 Markdown export.

Usage: python3 tools/build_data.py <path-to-az-140-md>
Copies img/ next to index.html and writes data/questions.js, which sets
window.AZ140 = {questions, cases, domains}. Questions that only the newer
365-question edition has (Q343 onwards) come from tools/extra/. Loading data as a script (not
fetch) lets index.html run straight from the file system.
"""
import html, json, re, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from interactive_src import SPECS  # noqa: E402
from solutions import load_solutions
from solutions._refs import R as REFS
from knowledge import load_cards, load_knowledge  # noqa: E402
from glossary import load_glossary  # noqa: E402
from sequences import PROCS  # noqa: E402
from identity_lab import IDLAB  # noqa: E402
from control_lab import CTLLAB  # noqa: E402
from cases_bi import CASES as CASES_BI  # noqa: E402
from translations import load_vi  # noqa: E402
from keywords import load_keywords, missing as kw_missing  # noqa: E402
from why_not import check as why_check, load_why  # noqa: E402
from learn_queries import Q as LEARN_Q  # noqa: E402

src = Path(sys.argv[1] if len(sys.argv) > 1 else "../az-140-md")
root = Path(__file__).resolve().parent.parent

DOMAINS = {
    1: "Plan and implement an Azure Virtual Desktop infrastructure",
    2: "Plan and implement identity and security",
    3: "Plan and implement user environments and apps",
    4: "Monitor and maintain an Azure Virtual Desktop infrastructure",
}
WEIGHTS = {1: 0.425, 2: 0.175, 3: 0.225, 4: 0.125}


def cases_html(md: str) -> dict:
    cases, cur, buf = {}, None, []

    def flush():
        if cur:
            cases[cur] = "\n".join(buf)

    for line in md.splitlines():
        m = re.match(r"^## (\w+)", line)
        if m:
            flush()
            cur, buf = m.group(1), []
            continue
        if not cur:
            continue
        s = line.strip()
        if not s or s.startswith(">") or s.startswith("Câu hỏi:"):
            continue  # OCR lines duplicate the images; the image is the source
        m = re.match(r"^!\[[^\]]*\]\(([^)]+)\)", s)
        if m:
            buf.append(f'<img class="zoom" src="{html.escape(m.group(1))}" alt="case exhibit">')
        elif s.startswith("####"):
            buf.append(f"<h4>{html.escape(s.lstrip('#').strip().rstrip(' -'))}</h4>")
        elif s.startswith("•"):
            buf.append(f'<p class="bul">{html.escape(s.lstrip("•").strip())}</p>')
        else:
            buf.append(f"<p>{html.escape(s)}</p>")
    flush()
    return cases


SOL = load_solutions()
qs = json.loads((src / "questions.json").read_text(encoding="utf-8"))
# Q343+ exist only in the newer PDF; "pdf" is their number there. Q1-Q342 keep
# their numbers because saved progress and the notes refer to them.
EXTRA = Path(__file__).resolve().parent / "extra"
qs += json.loads((EXTRA / "questions.json").read_text(encoding="utf-8"))
qs.sort(key=lambda q: q["id"])
assert len({q["id"] for q in qs}) == len(qs), "duplicate question id"
# The PDF prints these case questions without the case text in front of them,
# so the parser left them standalone. Their twins (Q326, Q332) carry the case.
CASE_FIX = {322: "Contoso", 324: "Contoso"}
for q in qs:
    q["case"] = CASE_FIX.get(q["id"], q["case"])
    q.pop("file", None)
    if q["type"] == "DRAG DROP":
        q["type"] = "DRAGDROP"
    if not isinstance(q["answer"], list):
        q["answer"] = []
    if q["id"] in SPECS:
        q["ix"] = SPECS[q["id"]]
    s = SOL.get(q["id"])
    if s:
        q["sol"], q["solRefs"] = s["text"], s["refs"]
        if s.get("warn"):
            q["warn"] = s["warn"]
        if s.get("ans"):
            q["origAnswer"], q["answer"] = q["answer"], s["ans"]

TOPICS, Q_TOPICS = load_knowledge(root / "knowledge", {i: s["keys"] for i, s in SOL.items()}, {q["id"] for q in qs}, set(REFS))
for q in qs:
    if q["id"] in Q_TOPICS:
        q["topics"] = Q_TOPICS[q["id"]]

KW = load_keywords(root / "knowledge" / "keywords.md")
for q in qs:
    if q["id"] in KW:
        bad = kw_missing(q, KW[q["id"]])
        if bad:
            sys.exit(f"keywords.md Q{q['id']}: not found in the question text: {bad}")
        q["kw"] = KW[q["id"]]

WHY = load_why(root / "knowledge" / "why-not.md")
for q in qs:
    bad = why_check(q, WHY.get(q["id"], []))
    if bad:
        sys.exit(f"why-not.md Q{q['id']}: {'; '.join(bad)}")
    if q["id"] in WHY:
        q["no"] = WHY[q["id"]]

SEQ_RE = re.compile(r"in sequence|(?:do|create|run|configure|modify|perform) first\?|\bfirst\?|\bnext\?|\bbefore you (?:can )?(?:deploy|publish)", re.I)


def is_seq(q):
    ix = q.get("ix") or {}
    if ix.get("kind") == "order" or any(str(it.get("label", "")).startswith("Step") for it in ix.get("items", [])):
        return True
    return any(isinstance(s, str) and SEQ_RE.search(s) for s in q["stem"])


QIDS = {q["id"] for q in qs}
TIDS = {t["id"] for t in TOPICS}
for p in PROCS:
    assert p["topic"] in TIDS, (p["id"], p["topic"])
    for i in p["qids"]:
        assert i in QIDS, (p["id"], i)
for s_ in IDLAB["scen"] + IDLAB["ca"] + IDLAB["presets"] + IDLAB["drill"]:
    for i in s_.get("qids", s_.get("q", [])):
        assert i in QIDS, (s_.get("id", s_.get("label")), i)
for s_ in CTLLAB["presets"] + CTLLAB["sort"] + CTLLAB["drill"]:
    for i in s_.get("qids", s_.get("q", [])):
        assert i in QIDS, (s_.get("id", s_.get("label")), i)
SEQ_Q = sorted({q["id"] for q in qs if is_seq(q)} | {i for p in PROCS for i in p["qids"]})

LEARN = {}
for k, u in REFS.items():
    if k in LEARN_Q:
        LEARN[u] = LEARN.get(u) or LEARN_Q[k]
no_query = sorted({u for q in qs for u in q.get("solRefs", [])} - set(LEARN))
if no_query:
    sys.exit(f"learn_queries.py: no search phrase for {no_query}")

data = {
    "domains": DOMAINS,
    "weights": WEIGHTS,
    "cases": cases_html((src / "cases.md").read_text(encoding="utf-8")),
    "knowledge": TOPICS,
    "cards": load_cards(root / "knowledge" / "cards.md", {t["id"] for t in TOPICS}),
    "casesBi": CASES_BI,
    "learnq": {u: t for u, t in LEARN.items() if t},
    "vi": load_vi(Path(__file__).resolve().parent / "translations"),
    "glossary": load_glossary(root / "knowledge" / "glossary.md", qs),
    "seq": {"procs": PROCS, "qids": SEQ_Q},
    "idlab": IDLAB,
    "ctllab": CTLLAB,
    "questions": qs,
}
(root / "data").mkdir(exist_ok=True)
(root / "data" / "questions.js").write_text(
    "window.AZ140 = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n",
    encoding="utf-8",
)
if (root / "img").exists():
    shutil.rmtree(root / "img")
shutil.copytree(src / "img", root / "img")
shutil.copytree(EXTRA / "img", root / "img", dirs_exist_ok=True)
print(f"{len(data['vi'])} translated sentences,", f"{len(data['glossary'])} glossary terms ({sum(1 for g in data['glossary'] if not g['n'])} unused),", f"{len(data['cards'])} cards, {sum(t['nquiz'] for t in TOPICS)} quick checks,", f"{len(TOPICS)} topics ({sum('topics' in q for q in qs)} questions linked), {sum('ix' in q for q in qs)} interactive, {sum('sol' in q for q in qs)} solutions, {sum('warn' in q for q in qs)} flagged,", f"{sum('kw' in q for q in qs)} with keywords, {sum(len(q.get('no', [])) for q in qs)} wrong choices explained,", f"{len(qs)} questions, {len(data['cases'])} cases, {len(list((root/'img').iterdir()))} images")
