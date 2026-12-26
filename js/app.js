/* AZ-140 practice app. Plain JS, no build step. Data comes from data/questions.js (window.AZ140). */
(() => {
  "use strict";

  const DATA = window.AZ140;
  const QS = DATA.questions;
  const BY_ID = new Map(QS.map((q) => [q.id, q]));
  const DOMAINS = DATA.domains;
  const DOMAIN_SHORT = { 1: "Hạ tầng AVD", 2: "Danh tính & bảo mật", 3: "Môi trường người dùng & ứng dụng", 4: "Giám sát & bảo trì" };
  const TYPES = {
    MCQ: "Một đáp án",
    MULTI: "Nhiều đáp án",
    YESNO: "Yes / No",
    HOTSPOT: "Hotspot",
    DRAGDROP: "Kéo thả",
  };
  const KN = DATA.knowledge || [];
  const KN_BY = new Map(KN.map((t) => [t.id, t]));
  const GL0 = DATA.glossary || [];
  const VI = DATA.vi || {};
  const VI_N = Object.keys(VI).length;
  // same sentence split as tools/build_data.py
  const viLine = (line) => line.split(/(?<=[.?!:])\s+(?=[A-Z✑•*])/).map((x) => x.trim()).filter(Boolean).map((x) => VI[x] || x).join(" ");
  const viText = (t) => { const v = String(t).split("\n").map(viLine).filter(Boolean); return v.join("\n"); };
  const hasVi = (t) => { const x = String(t).trim(); return !!VI[x] || String(t).split("\n").some((l) => l.split(/(?<=[.?!:])\s+(?=[A-Z✑•*])/).some((y) => VI[y.trim()])); };
  const trOn = () => !!prefs.tr && VI_N > 0;
  let GL = GL0; // GL0 plus the user's own words (P.mine), see rebuildGL()
  const AUTO = new Set(["MCQ", "MULTI", "YESNO"]);
  const PASS = 70;

  /* ---------- storage ---------- */
  const KEY = "az140.progress.v1";
  const SKEY = "az140.session.v1";
  const PKEY = "az140.prefs.v1";
  const load = (k, d) => { try { const v = JSON.parse(localStorage.getItem(k)); return v ?? d; } catch { return d; } };
  const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* storage unavailable */ } };
  const drop = (k) => { try { localStorage.removeItem(k); } catch { /* ignore */ } };

  let P = Object.assign({ stats: {}, bookmarks: [], exams: [], cards: {}, quiz: {}, vocab: [], mine: [], lab: {} }, load(KEY, {}));
  let S = load(SKEY, null); // active session
  let prefs = Object.assign({ theme: "", study: null, exam: null }, load(PKEY, {}));
  const saveP = () => save(KEY, P);
  let S0 = null; // the study/exam session, put aside while a lab round (S.lab) uses the same screen
  const saveS = () => (S && S.lab ? null : S ? save(SKEY, S) : drop(SKEY));
  const savePrefs = () => save(PKEY, prefs);

  const stat = (id) => P.stats[id];
  // picks: keys from wrongPicks(); s.p counts how often each wrong choice was made
  function record(id, ok, picks = []) {
    const s = P.stats[id] || { n: 0, c: 0 };
    s.n += 1; if (ok) s.c += 1; s.last = ok ? "c" : "w"; s.t = Date.now();
    if (picks.length) { s.p = s.p || {}; picks.forEach((k) => (s.p[k] = (s.p[k] || 0) + 1)); }
    P.stats[id] = s; saveP();
  }
  const isBook = (id) => P.bookmarks.includes(id);
  function toggleBook(id) {
    P.bookmarks = isBook(id) ? P.bookmarks.filter((x) => x !== id) : [...P.bookmarks, id];
    saveP();
  }
  const lastWrong = () => QS.filter((q) => stat(q.id)?.last === "w").map((q) => q.id);
  // wrong questions still to review, from every session: stat.m = when a lab or "Luyện ghi nhớ" finished the question; a newer miss brings it back
  const wrongIds = () => lastWrong().filter((id) => !(stat(id).m >= (stat(id).t || 0)));
  // questions finished in a lab before stat.m existed
  const markKnown = () => Object.entries(P.hlab || {}).forEach(([id, h]) => { const s = stat(id); if (s && !s.m && h.r >= 3) s.m = h.t; });
  markKnown();
  // "Câu hay sai": wrong at least 3 times and right less than half the time, most wrong first
  const nWrong = (id) => (stat(id) ? stat(id).n - stat(id).c : 0);
  const isHard = (id) => nWrong(id) >= 3 && stat(id).c * 2 < stat(id).n;
  const byWrong = (x, y) => nWrong(y) - nWrong(x) || x - y;
  const hardIds = () => QS.filter((q) => isHard(q.id)).map((q) => q.id).sort(byWrong);

  /* ---------- helpers ---------- */
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const app = $("#app");
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const linkify = (s) => esc(s).replace(/https?:\/\/[^\s<)]+[^\s<).,;:]/g, (u) => `<a href="${u}" target="_blank" rel="noopener">${u}</a>`);
  const blocks = (arr) => (arr || []).map((b) => (typeof b === "string" ? `<p>${linkify(b)}</p>` : `<img class="zoom" src="${esc(b.img)}" alt="exhibit">`)).join("");
  // Mini Markdown for the Vietnamese solutions: paragraphs, "- " / "1. " lists, **bold**, `code`.
  // Code spans become placeholders first, so **bold** may wrap `code`.
  const inl = (t) => {
    const codes = [];
    const s = String(t).split(/(`[^`]+`)/).map((seg, i) => (i % 2 ? (codes.push(`<code>${esc(seg.slice(1, -1))}</code>`), `\u0000${codes.length - 1}\u0000`) : esc(seg))).join("");
    return s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>").replace(/(^|[^*\w])\*([^*\s][^*]*?)\*(?!\w)/g, "$1<em>$2</em>").replace(/\u0000(\d+)\u0000/g, (_, n) => codes[n]);
  };
  const md = (text) => String(text || "").split(/\n\s*\n/).map((para) => {
    const lines = para.split("\n");
    let out = "", list = null, buf = [];
    const flushP = () => { if (buf.length) { out += `<p>${buf.map(inl).join("<br>")}</p>`; buf = []; } };
    const closeL = () => { if (list) { out += `</${list}>`; list = null; } };
    for (const ln of lines) {
      const m = ln.match(/^\s*(-|\d+\.)\s+(.*)$/);
      if (m) {
        const kind = m[1] === "-" ? "ul" : "ol";
        flushP(); if (list !== kind) { closeL(); out += `<${kind}>`; list = kind; }
        out += `<li>${inl(m[2])}</li>`;
      } else if (list && /^\s{2,}\S/.test(ln)) {
        out = out.replace(/<\/li>$/, `<br>${inl(ln.trim())}</li>`);
      } else { closeL(); buf.push(ln); }
    }
    flushP(); closeL();
    return out;
  }).join("");
  const learnTitle = (u) => {
    try { const seg = new URL(u).pathname.split("/").filter(Boolean).slice(1); return seg.join(" › ").replace(/-/g, " "); } catch (e) { return u; }
  };
  // "Vì sao các đáp án khác sai": every wrong choice with its reason, grouped by box for Hotspot questions
  function whyListHtml(q) {
    if (!(q.no || []).length) return "";
    let html = "", box = null;
    for (const [k, why] of q.no) {
      const i = k.indexOf("|"), b = i < 0 ? "" : k.slice(0, i);
      if (b !== box) {
        html += `${box === null ? "" : "</ul>"}${b !== "" && q.ix.items.length > 1 ? `<div class="wn-box">${esc(q.ix.items[+b].label)}</div>` : ""}<ul class="wn">`;
        box = b;
      }
      const name = i < 0 ? `<b>${k}.</b> ${esc(q.options.find((o) => o.key === k).text)}` : esc(k.slice(i + 1));
      html += `<li><div class="wn-c">${name}</div><div>${inl(why)}</div></li>`;
    }
    return `<div class="label">${hasIx(q) && q.no.every(([k]) => k[0] === "|") ? "Vì sao không dùng các lựa chọn còn lại" : "Vì sao các đáp án khác sai"}</div>${html}</ul>`;
  }
  function solHtml(q) {
    const orig = q.explanation.length ? blocks(q.explanation) : '<p class="muted">Tài liệu gốc không có giải thích cho câu này.</p>';
    const oldRefs = (q.refs || []).filter((u) => !(q.solRefs || []).includes(u));
    const refs = [...(q.solRefs || []), ...oldRefs];
    const refList = refs.length ? `<div class="label">Tài liệu Microsoft Learn</div><ul class="refs">${refs.map((u) => `<li><a href="${esc(u)}" target="_blank" rel="noopener">${esc(learnTitle(u))}</a>${LQ[u] ? `<div class="small muted">Tìm trên Learn: <a href="${esc(learnUrl(LQ[u]))}" target="_blank" rel="noopener">${esc(LQ[u])}</a></div>` : ""}</li>`).join("")}</ul>` : "";
    if (!q.sol) return `${kwListHtml(q)}<div class="label">Giải thích</div><div class="expl">${orig}</div>${refList}`;
    const warn = q.warn ? `<div class="sol-warn"><strong>⚠ Lưu ý về đáp án:</strong> ${inl(q.warn)}${q.origAnswer ? ` <span class="muted">(Đáp án gốc: ${esc(q.origAnswer.join(", "))})</span>` : ""}</div>` : "";
    const topics = (q.topics || []).filter((t) => KN_BY.has(t));
    const kn = topics.length ? `<div class="label">Kiến thức liên quan <span class="muted small">(bấm để mở ngay bên cạnh)</span></div><div class="kn-links">${topics.map((t) => `<button class="chip" data-kn="${t}" data-knq="${q.id}">📘 ${esc(KN_BY.get(t).title)}</button>`).join("")}</div>` : "";
    return `${kwListHtml(q)}<div class="label">Lời giải</div>${warn}<div class="sol">${md(q.sol)}</div>${whyListHtml(q)}${kn}${refList}
      <details class="orig"><summary>Giải thích gốc (tiếng Anh)</summary><div class="expl">${orig}</div></details>`;
  }
  const imgs = (arr, alt) => (arr || []).map((s) => `<img class="zoom" src="${esc(s)}" alt="${alt}">`).join("");
  const shuffle = (a) => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const pct = (a, b) => (b ? Math.round((a / b) * 100) : 0);
  const fmtTime = (ms) => { const t = Math.max(0, Math.round(ms / 1000)); const h = Math.floor(t / 3600), m = Math.floor((t % 3600) / 60), s = t % 60; return (h ? h + ":" + String(m).padStart(2, "0") : m) + ":" + String(s).padStart(2, "0"); };
  const fmtDate = (t) => new Date(t).toLocaleString("vi-VN", { dateStyle: "short", timeStyle: "short" });
  function toast(msg) { const t = $("#toast"); t.textContent = msg; t.hidden = false; clearTimeout(toast.h); toast.h = setTimeout(() => (t.hidden = true), 2200); }
  function confirmBox(text) {
    return new Promise((res) => {
      const d = $("#confirmDlg"); $("#confirmText").textContent = text;
      const ok = $("#confirmOk");
      const done = (v) => { ok.onclick = null; d.onclose = null; if (d.open) d.close(); res(v); };
      ok.onclick = () => done(true); d.onclose = () => done(false);
      d.showModal();
    });
  }

  /* correct option keys for auto-graded questions */
  function correctKeys(q) {
    if (q.type === "YESNO") {
      const want = (q.answer[0] || "").toLowerCase();
      return q.options.filter((o) => o.text.toLowerCase() === want).map((o) => o.key);
    }
    return q.answer.slice().sort();
  }
  const needCount = (q) => (q.type === "MULTI" ? correctKeys(q).length : 1);
  function gradeSel(q, sel) {
    const a = correctKeys(q), b = (sel || []).slice().sort();
    return a.length === b.length && a.every((x, i) => x === b[i]);
  }

  /* drag & drop with pointer events (mouse, touch, pen). Native HTML5 drag & drop
     does not fire on touch screens and can be swallowed when the page runs inside
     an embedding frame, so items are moved by hand: a ghost follows the pointer and
     the drop target is found with elementFromPoint. A press without movement stays
     a normal click, so tap-to-place keeps working.
     opts: items (selector of draggable elements), targets (selector of drop zones),
     drop(srcEl, targetEl) called on release over a target. */
  function ptrDrag(root, opts) {
    if (!root) return;
    root.onpointerdown = (e) => {
      if (e.button !== 0) return;
      const src = e.target.closest(opts.items);
      if (!src || !root.contains(src)) return;
      const x0 = e.clientX, y0 = e.clientY, r = src.getBoundingClientRect();
      let ghost = null, over = null;
      const at = (ev) => {
        if (ghost) ghost.style.display = "none";
        const el = document.elementFromPoint(ev.clientX, ev.clientY);
        if (ghost) ghost.style.display = "";
        const t = el && el.closest(opts.targets);
        return t && root.contains(t) ? t : null;
      };
      const mv = (ev) => {
        if (!ghost) {
          if (Math.hypot(ev.clientX - x0, ev.clientY - y0) < 6) return;
          ghost = src.cloneNode(true);
          ghost.className = src.className + " dd-ghost";
          Object.assign(ghost.style, { width: r.width + "px", left: r.left + "px", top: r.top + "px" });
          document.body.append(ghost);
          src.classList.add("dragging");
          getSelection()?.removeAllRanges();
        }
        ev.preventDefault();
        ghost.style.transform = `translate(${ev.clientX - x0}px, ${ev.clientY - y0}px)`;
        const t = at(ev);
        if (t !== over) { over?.classList.remove("over"); over = t; over?.classList.add("over"); }
      };
      const end = (ev) => {
        removeEventListener("pointermove", mv); removeEventListener("pointerup", end); removeEventListener("pointercancel", end);
        if (!ghost) return;
        const t = ev.type === "pointerup" ? at(ev) : null;
        ghost.remove(); src.classList.remove("dragging"); over?.classList.remove("over");
        // the release is not a click on whatever lies under the pointer
        const stop = (c) => { c.stopPropagation(); c.preventDefault(); };
        addEventListener("click", stop, { capture: true, once: true });
        setTimeout(() => removeEventListener("click", stop, { capture: true }), 0);
        if (t && t !== src) opts.drop(src, t);
      };
      addEventListener("pointermove", mv, { passive: false }); addEventListener("pointerup", end); addEventListener("pointercancel", end);
    };
  }

  /* interactive Hotspot / Drag & drop (q.ix) */
  const hasIx = (q) => !!q.ix;
  const isAuto = (q) => AUTO.has(q.type) || hasIx(q);
  const ixSlots = (ix) => (ix.kind === "order" ? ix.answer.map((a, i) => ({ label: "Bước " + (i + 1), answer: a })) : ix.items);
  function ixGrade(q, resp) {
    const ix = q.ix; resp = resp || [];
    if (ix.kind === "pick") {
      const per = ix.options.map((o) => resp.includes(o) === ix.answer.includes(o));
      return { ok: per.every(Boolean), right: ix.answer.filter((o) => resp.includes(o)).length, total: ix.answer.length, per };
    }
    const per = ixSlots(ix).map((it, i) => resp[i] === it.answer);
    return { ok: per.every(Boolean), right: per.filter(Boolean).length, total: per.length, per };
  }
  const answered = (q, a) => !!a && (a.sel.length > 0 || !!a.note || (a.resp || []).some(Boolean));
  const gradeQ = (q, a) => (hasIx(q) ? ixGrade(q, a.resp).ok : gradeSel(q, a.sel));

  /* wrong choices of one attempt: "C" for an option, "0|text" for a box, "|text" for an extra pick */
  function wrongPicks(q, a) {
    if (!hasIx(q)) { const ck = correctKeys(q); return (a.sel || []).filter((k) => !ck.includes(k)); }
    const resp = a.resp || [];
    if (q.ix.kind === "pick") return resp.filter((o) => o && !q.ix.answer.includes(o)).map((o) => "|" + o);
    return ixSlots(q.ix).flatMap((it, i) => (resp[i] && resp[i] !== it.answer ? [i + "|" + resp[i]] : []));
  }
  const pickCount = (id, k) => stat(id)?.p?.[k] || 0;
  // most repeated wrong choice of a question, for lists
  function topPick(q) {
    const top = Object.entries(stat(q.id)?.p || {}).sort((x, y) => y[1] - x[1])[0];
    if (!top) return "";
    const [k, n] = top, i = k.indexOf("|");
    const name = i < 0 ? k : i === 0 ? k.slice(1) : `${k.slice(i + 1)} ở mục ${+k.slice(0, i) + 1}`;
    return `${n > 1 ? "hay" : "từng"} chọn nhầm <b>${esc(name)}</b> (${n} lần)`;
  }
  // bold the words that differ between two similar options; null when they share too little
  function diffWords(x, y) {
    const a = x.split(/\s+/), b = y.split(/\s+/);
    const L = Array.from({ length: a.length + 1 }, () => new Array(b.length + 1).fill(0));
    for (let i = a.length - 1; i >= 0; i--) for (let j = b.length - 1; j >= 0; j--) L[i][j] = a[i] === b[j] ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
    if (L[0][0] * 2 < Math.min(a.length, b.length) || L[0][0] < 2) return null;
    const A1 = [], B1 = []; let i = 0, j = 0;
    while (i < a.length || j < b.length) {
      if (i < a.length && j < b.length && a[i] === b[j]) { A1.push(esc(a[i++])); B1.push(esc(b[j++])); }
      else if (j >= b.length || (i < a.length && L[i + 1][j] >= L[i][j + 1])) A1.push(`<b class="df">${esc(a[i++])}</b>`);
      else B1.push(`<b class="df">${esc(b[j++])}</b>`);
    }
    return [A1.join(" "), B1.join(" ")];
  }
  // why a wrong choice is wrong (q.no from knowledge/why-not.md); an item dragged to the wrong slot has no entry of its own
  const whyNot = (q, k) => { const no = q.no || [], t = "|" + k.slice(k.indexOf("|") + 1); return (no.find((x) => x[0] === k) || (k.includes("|") && no.find((x) => x[0] === t)) || [])[1] || ""; };
  function compareHtml(q, a) {
    const picks = wrongPicks(q, a), id = q.id;
    const times = (k) => { const n = pickCount(id, k); return n > 1 ? ` <span class="pill bad">đã chọn ${n} lần</span>` : ""; };
    const row = (cls, head, body) => `<div class="cmp-row ${cls}"><div class="cmp-h">${head}</div><div>${body}</div></div>`;
    let rows = "", diff = null;
    if (hasIx(q)) {
      const pick = q.ix.kind === "pick", resp = a.resp || [];
      rows = picks.map((k) => {
        const i = k.indexOf("|"), val = k.slice(i + 1);
        const why = whyNot(q, k), body = esc(val) + (why ? `<div class="cmp-why">${inl(why)}</div>` : "");
        if (pick) return row("bad", `Chọn thừa${times(k)}`, body);
        const it = ixSlots(q.ix)[+k.slice(0, i)];
        return `<div class="cmp-box"><div class="cmp-l">${esc(it.label)}</div>${row("bad", `Bạn chọn${times(k)}`, body)}${row("ok", "Đáp án đúng", esc(it.answer))}</div>`;
      }).join("");
      if (pick) rows += q.ix.answer.filter((o) => !resp.includes(o)).map((o) => row("ok", "Còn thiếu", esc(o))).join("");
    } else {
      const txt = (k) => q.options.find((o) => o.key === k)?.text || "";
      const miss = correctKeys(q).filter((k) => !a.sel.includes(k));
      if (picks.length === 1 && miss.length === 1) diff = diffWords(txt(picks[0]), txt(miss[0]));
      rows = picks.map((k) => { const why = whyNot(q, k);
        return row("bad", `Bạn chọn ${k}${times(k)}`, `${diff ? diff[0] : esc(txt(k))}${why ? `<div class="cmp-why">${inl(why)}</div>` : ""}`); }).join("")
        + miss.map((k) => row("ok", `${q.type === "MULTI" ? "Còn thiếu" : "Đáp án đúng"} ${k}`, diff ? diff[1] : esc(txt(k)))).join("");
    }
    if (!rows) return "";
    const rep = picks.some((k) => pickCount(id, k) > 1);
    return `<div class="cmp"><div class="label">${rep ? "Bạn đang lặp lại lỗi cũ" : "So sánh lựa chọn"}</div>${rows}
      ${diff ? '<div class="small muted">Chữ gạch chân là chỗ hai đáp án khác nhau.</div>' : ""}</div>`;
  }

  /* ---------- theme ---------- */
  function applyTheme() { if (prefs.theme) document.documentElement.dataset.theme = prefs.theme; else delete document.documentElement.dataset.theme; }
  $("#themeBtn").onclick = () => {
    const dark = prefs.theme ? prefs.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
    prefs.theme = dark ? "light" : "dark"; savePrefs(); applyTheme();
  };
  applyTheme();

  /* ---------- global UI: lightbox, case dialog ---------- */
  document.addEventListener("click", (e) => {
    // href="#" links are in-page actions: following one would clear the hash and route to home
    if (e.target.closest('a[href="#"]')) e.preventDefault();
    const z = e.target.closest("img.zoom");
    if (z) { const lb = $("#lightbox"); $("img", lb).src = z.src; lb.hidden = false; return; }
    if (e.target.closest("#lightbox")) { $("#lightbox").hidden = true; return; }
    const c = e.target.closest("[data-close]");
    if (c) c.closest("dialog").close();
    const cs = e.target.closest("[data-case]");
    if (cs) openCase(cs.dataset.case);
    const kn = e.target.closest("[data-kn]");
    if (kn) openKn(BY_ID.get(+kn.dataset.knq)?.topics || [kn.dataset.kn], kn.dataset.kn, +kn.dataset.knq);
  });
  const CASE_LANG = [["en", "English"], ["bi", "Song ngữ"], ["vi", "Tiếng Việt"]];
  function caseHtml(name, lang) {
    const B = (DATA.casesBi || {})[name];
    if (!B) return DATA.cases[name] || "<p>Không có nội dung.</p>";
    const two = (en, vi, tag, cls = "") => lang === "en" ? `<${tag} class="${cls}">${esc(en)}</${tag}>`
      : lang === "vi" ? `<${tag} class="${cls} vi-only">${esc(vi)}</${tag}>`
      : `<${tag} class="${cls}">${esc(en)}<span class="cs-vi">${esc(vi)}</span></${tag}>`;
    return B.map((b) => {
      if (b[0] === "h") return two(b[1], b[2], "h4");
      if (b[0] === "p") return two(b[1], b[2], "p");
      if (b[0] === "b") return two(b[1], b[2], "p", "bul");
      const [, img, hEn, hVi, rows] = b;
      if (lang === "en") return `<img class="zoom" src="${esc(img)}" alt="case exhibit">`;
      const cell = (en, vi) => (lang === "vi" || en === vi ? esc(vi) : `${esc(en)}<span class="cs-vi">${esc(vi)}</span>`);
      return `<div class="tbl-wrap"><table class="cs-tbl"><tr>${hEn.map((h, i) => `<th>${cell(h, hVi[i])}</th>`).join("")}</tr>
        ${rows.map(([en, vi]) => `<tr>${en.map((c, i) => `<td>${cell(c, vi[i])}</td>`).join("")}</tr>`).join("")}</table></div>
        <details class="orig small"><summary>Xem bảng gốc (hình)</summary><img class="zoom" src="${esc(img)}" alt="case exhibit"></details>`;
    }).join("");
  }
  function openCase(name, keep) {
    const lang = prefs.caseLang || "bi", body = $("#caseBody"), top = keep ? body.scrollTop : 0;
    $("#caseTitle").innerHTML = `Case study: ${esc(name)}${(DATA.casesBi || {})[name] ? `<span class="seg" role="group" aria-label="Ngôn ngữ">${CASE_LANG.map(([k, v]) => `<button type="button" class="${lang === k ? "on" : ""}" data-clang="${k}">${v}</button>`).join("")}</span>` : ""}`;
    body.innerHTML = caseHtml(name, lang);
    body.dataset.case = name;
    $$("[data-clang]").forEach((b) => (b.onclick = () => { prefs.caseLang = b.dataset.clang; savePrefs(); openCase(name, true); }));
    if (lang !== "vi") vocabMark(body, ".case h4, .case p, .cs-tbl td");
    if (!$("#caseDlg").open) $("#caseDlg").showModal();
    body.scrollTop = top;
  }

  /* ---------- router ---------- */
  let timerH = null;
  function route() {
    clearInterval(timerH);
    if (S && S.lab) S = S0;
    const h = location.hash.replace(/^#\/?/, "");
    const [view, arg] = h.split("/");
    $$(".nav a").forEach((a) => a.classList.toggle("on", a.dataset.nav === (view || "home") || (view === "quiz" && S && a.dataset.nav === S.mode) || (view === "vocab" && a.dataset.nav === "study") || ((view === "idlab" || view === "ctllab") && a.dataset.nav === "lab")));
    hideVpop(); hideKwPop(); hideSelBtn(); rebuildGL();
    window.scrollTo(0, 0);
    if (view !== "quiz") { hideKn(); hideLearn(); }
    if (view === "hardlab") { $('.nav a[data-nav="lab"]')?.classList.add("on"); return viewHardLab(arg); }
    if (view === "restlab") { $('.nav a[data-nav="lab"]')?.classList.add("on"); return viewRestLab(arg); }
    if (view === "memo") { $('.nav a[data-nav="study"]')?.classList.add("on"); return viewMemo(arg); }
    if (view === "cards") return viewCards(arg);
    if (view === "study" || view === "exam") return viewSetup(view);
    if (view === "quiz") return S ? viewQuiz() : go("");
    if (view === "result") return S && S.submitted ? viewResult() : go("");
    if (view === "browse") return viewBrowse(arg);
    if (view === "learn") return viewLearn(arg);
    if (view === "lab") return viewLab(arg);
    if (view === "idlab") return viewIdLab(arg);
    if (view === "ctllab") return viewCtlLab(arg);
    if (view === "vocab") return viewVocab(arg ? decodeURIComponent(arg) : "");
    return viewHome();
  }
  const go = (h) => { if (location.hash === "#/" + h) route(); else location.hash = "#/" + h; };
  window.addEventListener("hashchange", route);

  // On claude.ai a page may not download by itself: the viewer saves the file for it. Elsewhere a plain link does.
  const DL = window.claude?.use ? window.claude.use("downloads").catch(() => null) : null;
  async function exportFile() {
    const d = new Date(), two = (n) => String(n).padStart(2, "0");
    const name = `az140-tien-do-${d.getFullYear()}-${two(d.getMonth() + 1)}-${two(d.getDate())}.json`, data = JSON.stringify(P, null, 1);
    if (DL) {
      const dl = await DL;
      if (!dl) return toast("Chưa lưu được file ở cửa sổ này. Hãy mở trang trên trình duyệt rồi thử lại");
      try { await dl.save({ filename: name, data }); toast("Đã xuất file tiến độ"); }
      catch (err) { toast(err?.code === "declined" ? "Chưa lưu file vì bạn chưa xác nhận" : err?.code === "rate_limited" ? "Đang có một hộp lưu file khác, thử lại sau ít giây" : "Không lưu được file, hãy thử mở trang trên trình duyệt"); }
      return;
    }
    const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([data], { type: "application/json" })); a.download = name; a.click(); URL.revokeObjectURL(a.href);
  }

  /* ---------- home ---------- */
  function viewHome() {
    const seen = QS.filter((q) => stat(q.id));
    const corr = seen.filter((q) => stat(q.id).last === "c").length;
    const wrong = wrongIds().length, hard = hardIds();
    const dom = [1, 2, 3, 4].map((d) => {
      const all = QS.filter((q) => q.domain === d);
      const s = all.filter((q) => stat(q.id));
      const c = s.filter((q) => stat(q.id).last === "c").length;
      return { d, total: all.length, seen: s.length, c, w: s.length - c };
    });
    const resume = S && !S.submitted;
    app.innerHTML = `
      <h1>Ôn luyện AZ-140: Azure Virtual Desktop</h1>
      <p class="muted">${QS.length} câu, chia theo 4 domain của đề thi. Chế độ <b>Học</b> hiện đáp án và giải thích ngay. Chế độ <b>Thi</b> tính giờ và chỉ chấm điểm khi nộp bài. Tiến độ được lưu trên trình duyệt này.</p>
      ${resume ? `<div class="card row" style="border-color:var(--accent)"><div><b>Bạn đang ${S.mode === "exam" ? "làm bài thi" : "học"} dở:</b> ${esc(S.title)} · câu ${S.idx + 1}/${S.ids.length}</div><span class="spacer"></span><button class="btn primary" id="resume">Tiếp tục</button><button class="btn ghost danger" id="discard">Bỏ phiên này</button></div>` : ""}
      ${hlResumeCard("memo")}${hlResumeCard("hardlab")}${hlResumeCard("restlab")}
      <div class="grid g4" style="margin-top:16px">
        <div class="card stat"><div class="v tnum">${seen.length}<span class="muted small"> / ${QS.length}</span></div><div class="l">Câu đã làm</div></div>
        <div class="card stat"><div class="v tnum">${seen.length ? pct(corr, seen.length) + "%" : "–"}</div><div class="l">Đúng ở lần làm gần nhất</div></div>
        <div class="card stat"><div class="v tnum" style="color:var(--bad)">${wrong}</div><div class="l">Câu sai cần ôn</div></div>
        <div class="card stat"><div class="v tnum">${P.bookmarks.length}</div><div class="l">Câu đã đánh dấu ⭐</div></div>
      </div>
      <h2 class="section-title">Bắt đầu nhanh</h2>
      <div class="row">
        <button class="btn primary lg" data-q="study-new">Học câu chưa làm</button>
        <button class="btn lg" data-q="wrong" ${wrong ? "" : "disabled"}>Ôn ${wrong} câu sai</button>
        <button class="btn lg" data-q="memo" ${wrong ? "" : "disabled"} title="Gom câu sai của mọi phiên vào một lượt Luyện ghi nhớ">Ghi nhớ ${wrong} câu sai</button>
        <button class="btn lg" data-q="hard" ${hard.length ? "" : "disabled"} title="Câu sai từ 3 lần trở lên và đúng dưới một nửa số lần làm">Câu hay sai (${hard.length})</button>
        <button class="btn lg" data-q="book" ${P.bookmarks.length ? "" : "disabled"}>Ôn câu đánh dấu</button>
        <button class="btn lg" data-q="exam50">Thi thử 50 câu · 100 phút</button>
        <a class="btn lg" href="#/lab">Lab thứ tự &amp; quy trình</a>
        ${DATA.idlab ? `<a class="btn lg" href="#/idlab">Lab danh tính &amp; join domain</a>` : ""}
        ${DATA.ctllab ? `<a class="btn lg" href="#/ctllab">Lab RDP, NSG, Policy hay CA?</a>` : ""}
        <a class="btn lg" href="#/cards">Thẻ nhớ${CARDS.length && cardStats(CARDS).due ? ` (${cardStats(CARDS).due} đến hạn)` : ""}</a>
        ${GL.length ? `<a class="btn lg ghost" href="#/vocab">Từ vựng</a>` : ""}
        <a class="btn lg ghost" href="#/browse">Tra cứu câu hỏi</a>
      </div>
      ${hard.length ? `<h2 class="section-title">Câu hay sai</h2>
      <div class="card"><p class="small muted" style="margin-top:0">Câu sai từ 3 lần trở lên và đúng dưới một nửa. Câu ra khỏi danh sách khi số lần đúng đạt một nửa.</p>
        <ul class="hard-list">${hard.slice(0, 5).map((id) => { const q = BY_ID.get(id), tp = topPick(q); return `<li><a href="#" data-hard="${id}">Q${id}</a> <span class="pill bad tnum">đúng ${stat(id).c}/${stat(id).n}</span> <span class="small">${esc(firstLine(q))}</span>${tp ? `<div class="small muted">${tp}</div>` : ""}</li>`; }).join("")}</ul>
        <div class="row"><a class="btn primary" href="#/hardlab">Vào lab luyện nhớ đáp án</a><button class="btn" data-q="hard">Làm ${hard.length} câu hay sai</button><a class="btn ghost" href="#/browse" id="hardAll">Xem cả danh sách</a></div></div>` : ""}
      <h2 class="section-title">Tiến độ theo domain</h2>
      <div class="card">
        ${dom.map((x) => `
          <div class="dom-row">
            <div><b>Domain ${x.d}:</b> ${esc(DOMAINS[x.d])} <span class="muted small">(${Math.round(DATA.weights[x.d] * 100)}% đề thi)</span>
              <div class="muted small tnum">${x.seen}/${x.total} câu đã làm · ${x.c} đúng · ${x.w} sai</div></div>
            <div><div class="bar" title="${x.c} đúng, ${x.w} sai"><span class="ok" style="width:${pct(x.c, x.total)}%"></span><span class="bad" style="width:${pct(x.w, x.total)}%"></span></div>
              <div class="row small" style="margin-top:6px"><a href="#/study" data-dom="${x.d}">Học domain này</a></div></div>
          </div>`).join("")}
      </div>
      <h2 class="section-title">Lịch sử thi thử</h2>
      <div class="card">${P.exams.length ? `<div class="tbl-wrap"><table>
        <tr><th>Thời gian</th><th>Số câu</th><th>Điểm</th><th>Kết quả</th><th>Làm trong</th></tr>
        ${P.exams.slice().reverse().slice(0, 15).map((e) => `<tr><td>${fmtDate(e.t)}</td><td class="tnum">${e.total}</td><td class="tnum">${e.correct}/${e.graded} (${pct(e.correct, e.graded)}%)</td>
          <td><span class="pill ${pct(e.correct, e.graded) >= PASS ? "ok" : "bad"}">${pct(e.correct, e.graded) >= PASS ? "Đạt" : "Chưa đạt"}</span></td><td class="tnum">${fmtTime(e.dur)}</td></tr>`).join("")}
      </table></div>` : `<div class="empty">Chưa có bài thi nào. Ngưỡng đạt của đề thật là 700/1000, ở đây tính là ${PASS}% số câu đúng.</div>`}</div>
      <h2 class="section-title">Dữ liệu tiến độ</h2>
      <div class="card row">
        <span class="muted small">Tiến độ chỉ nằm trong trình duyệt này. Xuất ra file để chuyển sang máy khác.</span><span class="spacer"></span>
        <button class="btn" id="exp">Xuất file</button>
        <label class="btn">Nhập file<input type="file" id="imp" accept="application/json" hidden></label>
        <button class="btn danger" id="reset">Xóa tiến độ</button>
      </div>`;
    bindResume();
    if (resume) {
      $("#resume").onclick = () => go("quiz");
      $("#discard").onclick = async () => { if (await confirmBox("Bỏ phiên đang làm dở? Câu trả lời trong phiên này sẽ mất.")) { S = null; saveS(); route(); } };
    }
    $$("[data-q]").forEach((b) => (b.onclick = () => quick(b.dataset.q)));
    $$("[data-hard]").forEach((b) => (b.onclick = (e) => { e.preventDefault(); studyFrom(hard, hard.indexOf(+b.dataset.hard), "Câu hay sai"); }));
    if ($("#hardAll")) $("#hardAll").onclick = () => { viewBrowse.st = { kw: "", d: 0, t: "", s: "hard" }; };
    $$("[data-dom]").forEach((a) => (a.onclick = (e) => { e.preventDefault(); prefs.study = Object.assign(defaultCfg("study"), { domains: [+a.dataset.dom] }); savePrefs(); go("study"); }));
    $("#exp").onclick = exportFile;
    $("#imp").onchange = async (e) => {
      const f = e.target.files[0]; if (!f) return;
      try { const d = JSON.parse(await f.text()); if (!d || typeof d.stats !== "object") throw 0; P = Object.assign({ stats: {}, bookmarks: [], exams: [], cards: {}, quiz: {}, vocab: [], mine: [], lab: {} }, d); markKnown(); saveP(); toast("Đã nhập tiến độ"); route(); }
      catch { toast("File không hợp lệ"); }
    };
    $("#reset").onclick = async () => { if (await confirmBox("Xóa toàn bộ tiến độ, câu đánh dấu và lịch sử thi? Không hoàn tác được.")) { P = { stats: {}, bookmarks: [], exams: [], cards: {}, quiz: {}, vocab: [], mine: [], lab: {} }; saveP(); route(); } };
  }

  function quick(kind) {
    if (kind === "study-new") return startSession("study", Object.assign(defaultCfg("study"), { source: "new" }));
    if (kind === "wrong") return startSession("study", Object.assign(defaultCfg("study"), { source: "wrong" }));
    if (kind === "memo") return memoWrong();
    if (kind === "hard") return startSession("study", Object.assign(defaultCfg("study"), { source: "hard", order: "hard" }));
    if (kind === "book") return startSession("study", Object.assign(defaultCfg("study"), { source: "book" }));
    if (kind === "exam50") return startSession("exam", defaultCfg("exam"));
  }

  /* ---------- setup ---------- */
  function defaultCfg(mode) {
    return {
      domains: [1, 2, 3, 4], types: Object.keys(TYPES), source: "all", cases: "include", kw: "",
      order: mode === "exam" ? "random" : "id", count: mode === "exam" ? 50 : 0, minutes: 100, weighted: true, learn: true,
    };
  }
  function filterPool(cfg) {
    const kw = (cfg.kw || "").trim().toLowerCase();
    const wrong = new Set(wrongIds());
    return QS.filter((q) => {
      if (cfg.ids && !cfg.ids.includes(q.id)) return false;
      if (!cfg.domains.includes(q.domain) || !cfg.types.includes(q.type)) return false;
      if (cfg.cases === "exclude" && q.case) return false;
      if (cfg.cases === "only" && !q.case) return false;
      if (cfg.source === "new" && stat(q.id)) return false;
      if (cfg.source === "wrong" && !wrong.has(q.id)) return false;
      if (cfg.source === "hard" && !isHard(q.id)) return false;
      if (cfg.source === "book" && !isBook(q.id)) return false;
      if (kw) {
        if (/^#?\d+$/.test(kw)) return q.id === +kw.replace("#", "");
        const txt = [...q.stem, ...q.options.map((o) => o.text)].filter((s) => typeof s === "string").join(" ").toLowerCase();
        if (!txt.includes(kw)) return false;
      }
      return true;
    });
  }
  function pickIds(mode, cfg) {
    let pool = filterPool(cfg);
    const n = cfg.count > 0 ? Math.min(cfg.count, pool.length) : pool.length;
    if (mode === "exam" && cfg.weighted && n < pool.length) {
      // pick per domain by exam weight, then fill any shortfall at random
      const doms = cfg.domains, wsum = doms.reduce((a, d) => a + DATA.weights[d], 0);
      let picked = [];
      doms.forEach((d) => { const want = Math.round((n * DATA.weights[d]) / wsum); picked.push(...shuffle(pool.filter((q) => q.domain === d)).slice(0, want)); });
      picked = picked.slice(0, n);
      if (picked.length < n) { const have = new Set(picked); picked.push(...shuffle(pool.filter((q) => !have.has(q))).slice(0, n - picked.length)); }
      pool = picked;
    } else if (cfg.order === "random") pool = shuffle(pool).slice(0, n);
    else pool = pool.slice(0, n);
    if (cfg.order === "random") pool = shuffle(pool); else if (cfg.order === "hard") pool.sort((a, b) => byWrong(a.id, b.id)); else pool.sort((a, b) => a.id - b.id);
    // keep case-study questions grouped so the scenario is read once
    if (cfg.order === "random") {
      const out = [], seenCase = new Set();
      pool.forEach((q) => {
        if (!q.case) return out.push(q);
        if (seenCase.has(q.case)) return;
        seenCase.add(q.case); out.push(...pool.filter((x) => x.case === q.case));
      });
      pool = out;
    }
    return pool.map((q) => q.id);
  }

  function viewSetup(mode) {
    const cfg = Object.assign(defaultCfg(mode), prefs[mode] || {});
    const exam = mode === "exam";
    const cnt = (f) => QS.filter(f).length;
    app.innerHTML = `
      <h1>${exam ? "Thi thử" : "Học"}</h1>
      <p class="muted">${exam
        ? "Bài thi có giờ. Đáp án và giải thích chỉ hiện sau khi nộp bài. Mọi loại câu (kể cả Hotspot và Kéo thả) đều được chấm tự động."
        : "Trả lời là biết đúng sai ngay, kèm giải thích và link tài liệu. Hotspot dùng ô chọn và nút Yes/No, Kéo thả kéo được thật."}</p>
      ${!exam && GL.length ? `<div class="card row vocab-cta"><div><b>📖 Từ vựng đề thi:</b> ${GL.length} từ và cụm từ tiếng Anh hay gặp trong đề, có nghĩa tiếng Việt và câu ví dụ${P.vocab.length ? ` · đã thuộc ${P.vocab.length}` : ""}.
        <div class="small muted">Khi làm câu hỏi, từ khó được gạch chân chấm. Bấm vào từ để xem nghĩa ngay tại chỗ. Gặp từ chưa có thì bôi đen rồi bấm "Thêm vào từ điển".</div></div>
        <span class="spacer"></span><a class="btn primary" href="#/vocab">Mở từ điển</a></div>` : ""}
      ${exam ? "" : hlResumeCard("memo")}
      ${!exam && wrongIds().length ? `<div class="card row"><div><b>${wrongIds().length} câu sai cần ôn</b>, gom từ mọi phiên Học và Thi thử.
        <div class="small muted">Làm vài phiên rồi gom lại ghi nhớ một lần. Câu nào nhớ xong thì ra khỏi danh sách, sai lại thì vào lại.</div></div>
        <span class="spacer"></span><button class="btn" id="memoWrong">Ghi nhớ ${wrongIds().length} câu sai</button></div>` : ""}
      <form class="card" id="cfg">
        <fieldset><legend>Domain</legend><div class="chips">
          ${[1, 2, 3, 4].map((d) => `<label class="chip"><input type="checkbox" name="domains" value="${d}" ${cfg.domains.includes(d) ? "checked" : ""}>D${d}: ${DOMAIN_SHORT[d]} <span class="n">${cnt((q) => q.domain === d)}</span></label>`).join("")}
        </div></fieldset>
        <fieldset><legend>Loại câu</legend><div class="chips">
          ${Object.entries(TYPES).map(([k, v]) => `<label class="chip"><input type="checkbox" name="types" value="${k}" ${cfg.types.includes(k) ? "checked" : ""}>${v} <span class="n">${cnt((q) => q.type === k)}</span></label>`).join("")}
        </div><div class="row small" style="margin-top:6px"><a href="#" id="allTypes">Chọn tất cả loại</a></div></fieldset>
        <div class="grid g2">
          <fieldset><legend>Nguồn câu hỏi</legend><div class="chips">
            ${[["all", "Tất cả"], ["new", "Chưa làm"], ["wrong", `Câu sai cần ôn (${wrongIds().length})`], ["hard", `Câu hay sai (${hardIds().length})`], ["book", `Đánh dấu ⭐ (${P.bookmarks.length})`]].map(([k, v]) => `<label class="chip"><input type="radio" name="source" value="${k}" ${cfg.source === k ? "checked" : ""}>${v}</label>`).join("")}
          </div></fieldset>
          <fieldset><legend>Case study</legend><div class="chips">
            ${[["include", "Gồm cả case"], ["exclude", "Bỏ case"], ["only", "Chỉ case study"]].map(([k, v]) => `<label class="chip"><input type="radio" name="cases" value="${k}" ${cfg.cases === k ? "checked" : ""}>${v}</label>`).join("")}
          </div></fieldset>
          <fieldset><legend>Thứ tự</legend><div class="chips">
            ${[["id", "Theo số câu"], ["random", "Ngẫu nhiên"]].map(([k, v]) => `<label class="chip"><input type="radio" name="order" value="${k}" ${cfg.order === k ? "checked" : ""}>${v}</label>`).join("")}
          </div></fieldset>
          <fieldset><legend>Tìm theo từ khóa hoặc số câu</legend><input type="search" name="kw" value="${esc(cfg.kw)}" placeholder="vd: FSLogix, MSIX, 125"></fieldset>
          <fieldset><legend>Số câu</legend><div class="row"><input type="number" name="count" min="0" value="${cfg.count}"><span class="muted small">0 = tất cả câu phù hợp</span></div></fieldset>
          ${exam ? `<fieldset><legend>Thời gian</legend><div class="row"><input type="number" name="minutes" min="1" value="${cfg.minutes}"><span class="muted small">phút (đề thật: 100 phút)</span></div></fieldset>
          <fieldset><legend>Phân bổ</legend><label class="chip"><input type="checkbox" name="weighted" ${cfg.weighted ? "checked" : ""}>Chia số câu theo trọng số domain của đề thật</label></fieldset>
          <fieldset><legend>Microsoft Learn</legend><label class="chip"><input type="checkbox" name="learn" ${cfg.learn ? "checked" : ""}>Cho tra Learn khi làm bài, đồng hồ vẫn chạy (như thi thật)</label></fieldset>` : `<fieldset><legend>Số câu xoay vòng (khi luyện ghi nhớ)</legend>${hlWinBox()}</fieldset>`}
        </div>
        <div class="row" style="margin-top:6px"><span id="poolInfo" class="match"></span><span class="spacer"></span>
          <button type="button" class="btn ghost" id="resetCfg">Mặc định</button>
          ${exam ? "" : `<button type="button" class="btn lg" id="memoGo" title="Mỗi câu quay lại cho đến khi đúng ${HL_REPS} lần liên tiếp">Luyện ghi nhớ</button>`}
          <button type="submit" class="btn primary lg" id="go">${exam ? "Bắt đầu thi" : "Bắt đầu học"}</button></div>
      </form>`;
    const form = $("#cfg");
    const read = () => {
      const fd = new FormData(form);
      return {
        domains: fd.getAll("domains").map(Number), types: fd.getAll("types"), source: fd.get("source"), cases: fd.get("cases"),
        order: fd.get("order"), kw: fd.get("kw") || "", count: Math.max(0, +fd.get("count") || 0),
        minutes: Math.max(1, +fd.get("minutes") || cfg.minutes), weighted: exam ? fd.get("weighted") === "on" : cfg.weighted, learn: exam ? fd.get("learn") === "on" : cfg.learn,
      };
    };
    const upd = () => {
      const c = read(), n = filterPool(c).length, take = c.count > 0 ? Math.min(c.count, n) : n;
      $("#poolInfo").textContent = n ? `${n} câu phù hợp, sẽ làm ${take} câu` : "Không có câu nào phù hợp";
      $("#go").disabled = !n; if ($("#memoGo")) $("#memoGo").disabled = !n; prefs[mode] = c; savePrefs();
    };
    form.oninput = upd; form.onchange = upd; upd();
    $("#allTypes").onclick = (e) => { e.preventDefault(); $$("input[name=types]", form).forEach((i) => (i.checked = true)); upd(); };
    $("#resetCfg").onclick = () => { prefs[mode] = null; savePrefs(); viewSetup(mode); };
    form.onsubmit = (e) => { e.preventDefault(); startSession(mode, read()); };
    bindResume(); bindWin();
    if ($("#memoWrong")) $("#memoWrong").onclick = memoWrong;
    if ($("#memoGo")) $("#memoGo").onclick = () => { const ids = pickIds(mode, read()); if (ids.length) hlNew(ids, "memo"); };
  }

  async function startSession(mode, cfg) {
    if (S && !S.submitted && !(await confirmBox("Bạn đang có một phiên làm dở. Bắt đầu phiên mới sẽ bỏ phiên đó. Tiếp tục?"))) return;
    const ids = pickIds(mode, cfg);
    if (!ids.length) return toast("Không có câu nào phù hợp");
    const now = Date.now();
    const title = mode === "exam" ? `Thi thử ${ids.length} câu` : ({ new: "Câu chưa làm", wrong: "Ôn câu sai", hard: "Câu hay sai", book: "Câu đánh dấu", seq: "Câu thứ tự & quy trình" }[cfg.source] || "Học") + ` (${ids.length} câu)`;
    S = { mode, title, ids, idx: 0, ans: {}, flags: [], start: now, deadline: mode === "exam" ? now + cfg.minutes * 60000 : 0, submitted: false, learn: mode !== "exam" || cfg.learn !== false };
    saveS(); go("quiz");
  }

  /* ---------- quiz ---------- */
  const A = (id) => (S.ans[id] = S.ans[id] || { sel: [], note: "", done: false, self: null });
  const reviewing = () => S.mode === "exam" && S.submitted;
  const showKey = (id) => (S.mode === "study" ? A(id).done : S.submitted);

  function palClass(id) {
    if (S.lab) return hlCur(id) >= HL_REPS ? "ok" : hlCur(id) ? "pend" : HL.bad[id] ? "bad" : "";
    const a = S.ans[id], q = BY_ID.get(id);
    let c = "";
    if (reviewing() || S.mode === "study") {
      const r = resultOf(q);
      if (r === "c") c = "ok"; else if (r === "w") c = "bad"; else if (r === "p") c = "pend";
    } else if (answered(q, a)) c = "done";
    if (S.flags.includes(id)) c += " flag";
    return c;
  }
  // "c" correct, "w" wrong, "p" pending self-grade, "" not answered/revealed
  function resultOf(q) {
    const a = S.ans[q.id];
    if (S.mode === "study" && !(a && a.done)) return "";
    if (isAuto(q)) return answered(q, a) ? (gradeQ(q, a) ? "c" : "w") : S.submitted ? "w" : "";
    return a && a.self ? a.self : "p";
  }

  function viewQuiz() {
    const id = S.ids[S.idx], q = S.lab ? S.q : BY_ID.get(id), a = A(id);
    const key = showKey(id), exam = S.mode === "exam", auto = AUTO.has(q.type), ix = hasIx(q);
    const ck = auto ? correctKeys(q) : [];
    const multi = q.type === "MULTI";
    const optCls = (o) => {
      const sel = a.sel.includes(o.key);
      if (!key) return sel ? "sel" : "";
      if (ck.includes(o.key)) return "right";
      return sel ? "wrong" : "";
    };
    const r = resultOf(q);
    app.innerHTML = `
      <div class="qbar">
        ${S.lab ? `<a class="btn ghost" href="#/${S.lab}">← ${S.lab === "memo" ? "Học" : "Danh sách"}</a>` : `<a class="btn ghost" href="#/">← Tổng quan</a>`}
        <b>${esc(S.title)}</b>${reviewing() ? ' <span class="pill warn">Xem lại</span>' : ""}
        <span class="spacer"></span>
        ${exam && !S.submitted ? `<span class="timer tnum" id="timer">--:--</span><button class="btn primary" id="submit">Nộp bài</button>` : ""}
        ${reviewing() ? `<a class="btn primary" href="#/result">Kết quả</a>` : ""}
        ${VI_N ? `<button class="btn ${trOn() ? "on" : ""}" id="trBtn" title="Hiện/ẩn bản dịch tiếng Việt dưới câu hỏi (phím T)">🇻🇳 Dịch</button>` : ""}
        ${GL.length ? `<button class="btn ${vocabOn() ? "on" : ""}" id="vocabBtn" title="Bật/tắt gạch chân từ vựng (phím V)">Aa Từ vựng</button>` : ""}
        ${q.kw && knAllowed() && !key ? `<button class="btn ${prefs.kw ? "on" : ""}" id="kwBtn" title="Tô sáng từ khóa quyết định đáp án ngay khi đọc đề (phím H). Sau khi kiểm tra, từ khóa luôn được tô kèm giải thích.">🔑 Gợi ý từ khóa</button>` : ""}
        ${knAllowed() ? `<button class="btn ${prefs.kn ? "on" : ""}" id="knBtn" title="Mở/ẩn panel kiến thức bên cạnh (phím K)">📘 Kiến thức</button>` : ""}
        ${learnAllowed() ? `<button class="btn ${LD.open ? "on" : ""}" id="learnBtn" title="Tra Microsoft Learn như trong phòng thi (phím L)">📖 Microsoft Learn</button>` : ""}
        ${S.mode === "study" ? `<button class="btn" id="finish">Kết thúc</button>` : ""}
      </div>
      <div class="quiz">
        <section class="card" id="qcard">
          <div class="badges">
            <span class="badge acc">${S.lab ? `Đã nhớ ${hlKnown()}/${HL.n}` : `Câu ${S.idx + 1}/${S.ids.length}`}</span>
            ${S.lab ? `<span class="badge hl-run" title="Đúng ${HL_REPS} lần liên tiếp là xong câu này">Đúng liên tiếp ${Array.from({ length: HL_REPS }, (_, i) => `<i class="${i < hlCur(id) ? "on" : ""}"></i>`).join("")} ${Math.min(hlCur(id), HL_REPS)}/${HL_REPS}</span>` : ""}
            <span class="badge">Q${q.id}</span>
            <span class="badge">D${q.domain}: ${DOMAIN_SHORT[q.domain]}</span>
            <span class="badge">${TYPES[q.type]}</span>
            ${q.case ? `<button class="badge acc" data-case="${q.case}">📄 Case: ${q.case}</button>` : ""}
            ${stat(q.id) && !reviewing() ? `<span class="badge">Đã làm ${stat(q.id).n} lần, đúng ${stat(q.id).c}</span>` : ""}
          </div>
          ${q.case ? `<p class="small muted">Câu này thuộc case study ${q.case}. <a href="#" data-case="${q.case}">Đọc case study</a>.</p>` : ""}
          <div class="stem">${trOn() ? q.stem.map((b) => (typeof b === "string" ? `<p>${linkify(b)}</p>${hasVi(b) ? `<p class="tr">${esc(viText(b)).replace(/\n/g, "<br>")}</p>` : ""}` : blocks([b]))).join("") : blocks(q.stem)}</div>
          ${ix ? ixHtml(q, a, key) : auto ? `
            ${multi ? `<p class="small muted">Chọn ${needCount(q)} đáp án.</p>` : ""}
            <div class="opts">${q.options.map((o, i) => `<button class="opt ${optCls(o)}" data-k="${o.key}" ${key ? "disabled" : ""}><span class="k">${S.lab && !key ? i + 1 : o.key}</span><span>${linkify(o.text)}${trOn() && hasVi(o.text) ? `<span class="tr">${esc(viText(o.text))}</span>` : ""}</span></button>`).join("")}</div>
          ` : `
            <div class="label">Answer area</div>
            <div class="area">${imgs(q.answer_area, "answer area")}</div>
            ${!key || a.note ? `<div class="label">Câu trả lời của bạn (ghi chú để tự đối chiếu)</div>
              <textarea id="note" placeholder="vd: Box 1: TXT, Box 2: ..." ${key ? "readonly" : ""}>${esc(a.note)}</textarea>` : ""}
          `}
          <div class="actions">
            ${S.mode === "study" && !key ? (ix ? `<button class="btn primary" id="check" ${answered(q, a) ? "" : "disabled"}>Kiểm tra</button>` : auto
              ? (multi ? `<button class="btn primary" id="check" ${a.sel.length ? "" : "disabled"}>Kiểm tra</button>` : "")
              : `<button class="btn primary" id="reveal">Hiện đáp án</button>`) : ""}
            <button class="btn ${isBook(id) ? "on" : ""}" id="book" title="Đánh dấu để ôn lại (phím S)">${isBook(id) ? "⭐ Đã đánh dấu" : "☆ Đánh dấu"}</button>
            ${exam && !S.submitted ? `<button class="btn ${S.flags.includes(id) ? "on" : ""}" id="flag" title="Xem lại trước khi nộp (phím R)">🚩 ${S.flags.includes(id) ? "Đã gắn cờ" : "Gắn cờ xem lại"}</button>` : ""}
            <span class="spacer"></span>
            ${S.lab ? "" : `<button class="btn" id="prev" ${S.idx ? "" : "disabled"}>← Trước</button>`}
            <button class="btn ${key || exam ? "primary" : ""}" id="next">${S.lab ? (key && !hlAfter().length ? "Xem kết quả" : "Tiếp →") : S.idx < S.ids.length - 1 ? "Tiếp →" : S.mode === "study" ? "Xong" : reviewing() ? "Kết quả" : "Nộp bài"}</button>
          </div>
          ${key ? revealHtml(q, a, r) : ""}
        </section>
        <aside class="card palette">
          <div class="row small" style="margin-bottom:8px"><b>Danh sách câu</b><span class="spacer"></span><span class="muted tnum" id="palInfo"></span></div>
          <div class="pal-grid">${S.ids.map((x, i) => `<button class="${palClass(x)} ${i === S.idx ? "cur" : ""}" data-i="${i}" title="Q${x}">${i + 1}</button>`).join("")}</div>
          <div class="legend">${S.lab
            ? `<span><i style="background:var(--ok-soft);border-color:var(--ok)"></i>Đã nhớ</span><span><i style="background:var(--warn-soft);border-color:var(--warn)"></i>Đang luyện</span><span><i style="background:var(--bad-soft);border-color:var(--bad)"></i>Sai lần gần nhất</span>`
            : exam && !S.submitted
            ? `<span><i style="background:var(--accent-soft);border-color:var(--accent)"></i>Đã trả lời</span><span><i style="background:var(--warn)"></i>Gắn cờ</span>`
            : `<span><i style="background:var(--ok-soft);border-color:var(--ok)"></i>Đúng</span><span><i style="background:var(--bad-soft);border-color:var(--bad)"></i>Sai</span>`}</div>
          <div class="kbd">${ix ? (q.ix.kind === "drag" || q.ix.kind === "order" ? "Kéo thả, hoặc bấm một lựa chọn rồi bấm vào ô · " : "") : S.lab ? "<kbd>1</kbd>–<kbd>6</kbd> chọn · " : "<kbd>A</kbd>–<kbd>F</kbd> chọn · "}<kbd>Enter</kbd> kiểm tra/tiếp · ${S.lab ? "" : "<kbd>←</kbd>"}<kbd>→</kbd> chuyển câu · <kbd>S</kbd> đánh dấu${exam ? " · <kbd>R</kbd> gắn cờ" : ""}${GL.length ? " · <kbd>V</kbd> gạch chân từ vựng" : ""}${q.kw && knAllowed() && !key ? " · <kbd>H</kbd> gợi ý từ khóa" : ""}${VI_N ? " · <kbd>T</kbd> bản dịch" : ""}${learnAllowed() ? " · <kbd>L</kbd> Microsoft Learn" : ""}</div>
        </aside>
      </div>`;
    bindQuiz(q, a);
    if (trOn()) $$(".ix-label, .dd-label, .dd-item, table.yn td, .pick-item", $("#qcard")).forEach((el) => {
      const t = [...el.childNodes].find((n) => n.nodeType === 3 && n.nodeValue.trim());
      const txt = t ? t.nodeValue.trim() : "";
      if (txt && VI[txt]) el.insertAdjacentHTML("beforeend", `<span class="tr">${esc(VI[txt])}</span>`);
    });
    if (q.kw && knAllowed() && (key || prefs.kw)) kwMark($("#qcard"), q, key);
    vocabMark($("#qcard"));
    if ($("#trBtn")) $("#trBtn").onclick = () => { prefs.tr = !prefs.tr; savePrefs(); const y = scrollY; viewQuiz(); scrollTo(0, y); };
    if ($("#kwBtn")) $("#kwBtn").onclick = () => { prefs.kw = !prefs.kw; savePrefs(); viewQuiz(); toast(prefs.kw ? "Đã bật gợi ý từ khóa trước khi trả lời" : "Đã tắt gợi ý từ khóa. Từ khóa vẫn hiện sau khi kiểm tra"); };
    if ($("#vocabBtn")) $("#vocabBtn").onclick = () => { prefs.vocab = !vocabOn(); savePrefs(); viewQuiz(); toast(vocabOn() ? "Đã bật gạch chân từ vựng" : "Đã tắt gạch chân từ vựng"); };
    updPalInfo();
    if (S.lk && (S.lk.id !== id || key)) stopLookup();
    if (LD.open && learnAllowed()) { hideKn(); renderLearn(); } else if (LD.open) hideLearn();
    if (!LD.open && knAllowed() && prefs.kn) openKn(q.topics || [], null, q.id, true); else hideKn();
    if ($("#learnBtn")) $("#learnBtn").onclick = () => (LD.open ? hideLearn() : openLearn());
    if ($("#knBtn")) $("#knBtn").onclick = () => (prefs.kn ? closeKn() : openKn(q.topics || [], null, q.id));
    if (exam && !S.submitted) startTimer();
  }

  function revealHtml(q, a, r) {
    const auto = AUTO.has(q.type);
    let verdict = "";
    const lab = S.lab ? hlNote(q.id, r) : "";
    if (hasIx(q)) {
      const g = ixGrade(q, a.resp);
      verdict = !answered(q, a) ? `<div class="verdict bad">Bạn chưa trả lời. Đáp án đúng được đánh dấu ở trên.</div>`
        : g.ok ? `<div class="verdict ok">✓ Chính xác</div>` : `<div class="verdict bad">✗ Chưa đúng: ${g.right}/${g.total} ${q.ix.kind === "pick" ? "mục đúng đã chọn" : "ô đúng"}. Xem đáp án đúng ở trên.</div>`;
      return `<div class="reveal">${verdict}${lab}
        ${r === "w" && answered(q, a) ? compareHtml(q, a) : ""}
        <details class="orig"><summary>Xem hình đáp án gốc</summary>${imgs(q.answer_imgs, "đáp án")}</details>
        ${solHtml(q)}
      </div>`;
    }
    if (auto) verdict = !a.sel.length ? `<div class="verdict bad">Bạn chưa trả lời. Đáp án đúng: ${correctKeys(q).join(", ")}</div>`
      : r === "c" ? `<div class="verdict ok">✓ Chính xác</div>` : `<div class="verdict bad">✗ Chưa đúng. Đáp án đúng: ${correctKeys(q).join(", ")}</div>`;
    else verdict = `<div class="verdict ${a.self === "c" ? "ok" : a.self === "w" ? "bad" : "warn"}">
        <div class="row"><span>${a.self === "c" ? "✓ Bạn tự chấm: đúng" : a.self === "w" ? "✗ Bạn tự chấm: sai" : "So với đáp án bên dưới, bạn làm đúng không?"}</span><span class="spacer"></span>
        <button class="btn ${a.self === "c" ? "on" : ""}" data-self="c">Tôi làm đúng</button><button class="btn ${a.self === "w" ? "on" : ""}" data-self="w">Tôi làm sai</button></div></div>`;
    return `<div class="reveal">
      ${verdict}${lab}
      ${auto && r === "w" && a.sel.length ? compareHtml(q, a) : ""}
      ${!auto ? `<div class="key"><div class="label">Đáp án</div>${imgs(q.answer_imgs, "đáp án")}
        ${q.answer_text.length ? `<div class="small muted">Đọc tự động từ hình (có thể sai chính tả, hình là chuẩn):</div><ul>${q.answer_text.map((t) => `<li>${esc(t)}</li>`).join("")}</ul>` : ""}</div>` : ""}
      ${solHtml(q)}
    </div>`;
  }

  function updPalInfo() {
    const el = $("#palInfo"); if (!el) return;
    if (S.lab) { el.textContent = `${hlKnown()}/${HL.n} đã nhớ`; return; }
    if (S.mode === "exam" && !S.submitted) {
      const n = S.ids.filter((x) => answered(BY_ID.get(x), S.ans[x])).length;
      el.textContent = `${n}/${S.ids.length} đã trả lời`;
    } else {
      const rs = S.ids.map((x) => resultOf(BY_ID.get(x)));
      el.textContent = `${rs.filter((x) => x === "c").length} đúng · ${rs.filter((x) => x === "w").length} sai`;
    }
  }

  function bindQuiz(q, a) {
    const id = q.id, auto = AUTO.has(q.type), multi = q.type === "MULTI";
    $$(".opt").forEach((b) => (b.onclick = () => choose(b.dataset.k)));
    if (hasIx(q)) bindIx(q, a);
    const note = $("#note");
    if (note && !note.readOnly) note.oninput = () => { a.note = note.value; saveS(); refreshPal(); };
    $("#check")?.addEventListener("click", check);
    $("#reveal")?.addEventListener("click", () => { a.done = true; saveS(); viewQuiz(); });
    $$("[data-self]").forEach((b) => (b.onclick = () => selfGrade(b.dataset.self)));
    $("#book").onclick = () => { toggleBook(id); viewQuiz(); toast(isBook(id) ? "Đã đánh dấu câu này" : "Đã bỏ đánh dấu"); };
    $("#flag")?.addEventListener("click", () => { S.flags = S.flags.includes(id) ? S.flags.filter((x) => x !== id) : [...S.flags, id]; saveS(); viewQuiz(); });
    if ($("#prev")) $("#prev").onclick = () => move(-1);
    $("#next").onclick = next;
    $$(".pal-grid button").forEach((b) => (b.onclick = () => { if (S.lab) return hlJump(S.ids[+b.dataset.i]); S.idx = +b.dataset.i; saveS(); viewQuiz(); scrollTopCard(); }));
    $("#submit")?.addEventListener("click", () => submit(false));
    $("#finish")?.addEventListener("click", () => (S.lab ? go(S.lab) : finishStudy()));
    const keep = S.lab ? hlCheck : record; // lab answers stay out of the normal statistics

    function choose(k) {
      if (showKey(id)) return;
      if (multi) a.sel = a.sel.includes(k) ? a.sel.filter((x) => x !== k) : [...a.sel, k];
      else a.sel = [k];
      saveS();
      if (S.mode === "study" && !multi) return check();
      viewQuiz();
    }
    function check() {
      if (hasIx(q)) {
        if (!answered(q, a)) return;
        a.done = true; keep(id, ixGrade(q, a.resp).ok, wrongPicks(q, a)); saveS(); viewQuiz(); return;
      }
      if (!a.sel.length) return;
      if (multi && a.sel.length !== needCount(q) && !check.warned) { check.warned = true; toast(`Câu này cần chọn ${needCount(q)} đáp án`); return; }
      check.warned = false;
      a.done = true; keep(id, gradeSel(q, a.sel), wrongPicks(q, a)); saveS(); viewQuiz();
    }
    function selfGrade(v) {
      const before = a.self; a.self = v; saveS();
      if (before !== v) {
        if (before) { // replace previous self-grade instead of counting twice
          const s = P.stats[id]; if (s) { s.n -= 1; if (before === "c") s.c -= 1; }
        }
        record(id, v === "c");
      }
      if (reviewing()) recalcExam();
      viewQuiz();
    }
    function next() {
      if (S.mode === "study" && !showKey(id)) {
        if ((auto && a.sel.length) || (hasIx(q) && answered(q, a))) return check();
      }
      if (S.lab) return hlNext();
      if (S.idx < S.ids.length - 1) return move(1);
      if (S.mode === "study") return finishStudy();
      if (reviewing()) return go("result");
      submit(false);
    }
    // keyboard
    document.onkeydown = (e) => {
      if (!(location.hash.startsWith("#/quiz") || (S && S.lab)) || e.target.matches("textarea, input, select") || e.metaKey || e.ctrlKey || e.altKey || $("dialog[open]")) return;
      const k = e.key.toUpperCase();
      if (auto && !S.lab && /^[A-H]$/.test(k) && q.options.some((o) => o.key === k)) { e.preventDefault(); return choose(k); }
      if (/^[1-8]$/.test(k) && auto && q.options[+k - 1]) { e.preventDefault(); return choose(q.options[+k - 1].key); }
      if (k === "K" && $("#knBtn")) { e.preventDefault(); return $("#knBtn").click(); }
      if (k === "V" && $("#vocabBtn")) { e.preventDefault(); return $("#vocabBtn").click(); }
      if (k === "T" && $("#trBtn")) { e.preventDefault(); return $("#trBtn").click(); }
      if (k === "H" && $("#kwBtn")) { e.preventDefault(); return $("#kwBtn").click(); }
      if (k === "L" && $("#learnBtn")) { e.preventDefault(); return $("#learnBtn").click(); }
      if (k === "ARROWRIGHT") { e.preventDefault(); return move(1); }
      if (k === "ARROWLEFT") { e.preventDefault(); return move(-1); }
      if (k === "ENTER") { e.preventDefault(); return next(); }
      if (k === "S") return $("#book").click();
      if (k === "R" && $("#flag")) return $("#flag").click();
    };
  }
  /* ---------- interactive answer areas ---------- */
  let ddPick = null; // tapped pool item, for click/tap placement
  function ixHtml(q, a, key) {
    const ix = q.ix, resp = (a.resp = a.resp || []);
    const g = key ? ixGrade(q, resp) : null;
    const mark = (i) => (g ? (g.per[i] ? " right" : " wrong") : "");
    const fix = (i, ans) => (g && !g.per[i] ? `<div class="ix-fix">Đáp án đúng: <b>${esc(ans)}</b></div>` : "");
    const orig = `<details class="orig"><summary>Xem hình Answer area gốc</summary>${imgs(q.answer_area, "answer area")}</details>`;
    if (ix.kind === "select") {
      return `<div class="label">Answer area</div><div class="ix">${ix.items.map((it, i) => `
        <div class="ix-row${mark(i)}"><div class="ix-label">${esc(it.label)}</div>
          <select data-ix="${i}" ${key ? "disabled" : ""} aria-label="${esc(it.label)}"><option value="">— Chọn —</option>
            ${it.options.map((o, j) => `<option value="${j}" ${resp[i] === o ? "selected" : ""}>${esc(o)}</option>`).join("")}</select>${fix(i, it.answer)}</div>`).join("")}</div>${orig}`;
    }
    if (ix.kind === "yesno") {
      return `<div class="label">Answer area</div><div class="ix"><table class="yn"><tr><th>Statements</th><th>Yes</th><th>No</th></tr>
        ${ix.items.map((it, i) => `<tr class="${mark(i).trim()}"><td>${esc(it.label)}${fix(i, it.answer)}</td>
          ${["Yes", "No"].map((v) => `<td class="c"><label class="yn-opt${g && it.answer === v ? " key" : ""}"><input type="radio" name="yn${i}" value="${v}" data-yn="${i}" ${resp[i] === v ? "checked" : ""} ${key ? "disabled" : ""}><span class="sr">${v}</span></label></td>`).join("")}</tr>`).join("")}
        </table></div>${orig}`;
    }
    if (ix.kind === "pick") {
      return `<div class="label">Answer area: chọn tất cả mục cần dùng</div><div class="area">${imgs(q.answer_area, "answer area")}</div>
        <div class="ix pick">${ix.options.map((o, i) => { const on = resp.includes(o), want = ix.answer.includes(o);
          const c = g ? (want ? (on ? " right" : " miss") : on ? " wrong" : "") : on ? " sel" : "";
          return `<label class="pick-item${c}"><input type="checkbox" data-pk="${i}" ${on ? "checked" : ""} ${key ? "disabled" : ""}>${esc(o)}</label>`; }).join("")}</div>`;
    }
    // drag / order
    const slots = ixSlots(ix);
    const used = new Set(resp.filter(Boolean));
    return `<div class="dd${key ? " locked" : ""}">
      <div class="dd-pool"><div class="label">${ix.kind === "order" ? "Actions" : "Lựa chọn"}</div>
        ${ix.pool.map((p, j) => `<div class="dd-item${!ix.reuse && used.has(p) ? " used" : ""}${ddPick === j ? " picked" : ""}" ${key ? "" : 'tabindex="0"'} data-p="${j}">${esc(p)}</div>`).join("")}
        ${ix.reuse && !key ? '<div class="small muted">Mỗi lựa chọn có thể dùng nhiều lần.</div>' : ""}</div>
      <div class="dd-area"><div class="label">Answer area${ix.kind === "order" ? " (đúng thứ tự)" : ""}</div>
        ${slots.map((s, i) => `<div class="dd-row"><span class="dd-label">${esc(s.label)}</span>
          <div class="dd-slot${resp[i] ? " filled" : ""}${mark(i)}" data-s="${i}">${resp[i] ? esc(resp[i]) : '<span class="muted">Kéo vào đây</span>'}</div></div>${fix(i, s.answer)}`).join("")}
        ${!key ? '<div class="small muted">Bấm vào ô đã điền để bỏ ra.</div>' : ""}</div>
    </div>${orig}`;
  }

  function bindIx(q, a) {
    if (showKey(q.id)) return;
    const ix = q.ix, resp = (a.resp = a.resp || []);
    const changed = () => { saveS(); viewQuiz(); };
    $$("select[data-ix]").forEach((el) => (el.onchange = () => { const i = +el.dataset.ix; resp[i] = el.value === "" ? null : ix.items[i].options[+el.value]; saveS(); refreshPal(); $("#check") && ($("#check").disabled = !answered(q, a)); }));
    $$("input[data-yn]").forEach((el) => (el.onchange = () => { resp[+el.dataset.yn] = el.value; saveS(); refreshPal(); $("#check") && ($("#check").disabled = !answered(q, a)); }));
    $$("input[data-pk]").forEach((el) => (el.onchange = () => {
      const o = ix.options[+el.dataset.pk];
      a.resp = el.checked ? [...resp.filter((x) => x !== o), o] : resp.filter((x) => x !== o); changed();
    }));
    if (ix.kind !== "drag" && ix.kind !== "order") return;
    const place = (j, i) => {
      const val = ix.pool[j];
      if (!ix.reuse) resp.forEach((v, k) => { if (v === val) resp[k] = null; });
      resp[i] = val; ddPick = null; changed();
    };
    $$(".dd-item").forEach((el) => {
      const j = +el.dataset.p;
      el.onclick = () => { if (el.classList.contains("used")) return; ddPick = ddPick === j ? null : j; viewQuiz(); };
      el.onkeydown = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); e.stopPropagation(); el.click(); } };
    });
    $$(".dd-slot").forEach((el) => {
      const i = +el.dataset.s;
      el.onclick = () => { if (ddPick !== null) place(ddPick, i); else if (resp[i]) { resp[i] = null; changed(); } };
    });
    // drag a choice onto a slot, a filled slot onto another (swap) or back onto the pool (clear)
    ptrDrag($(".dd"), {
      items: ".dd-item:not(.used), .dd-slot.filled",
      targets: ".dd-slot, .dd-pool",
      drop: (src, t) => {
        const s = src.dataset.s, i = t.dataset.s;
        if (s === undefined) { if (i !== undefined) place(+src.dataset.p, +i); return; }
        if (i === undefined) { resp[+s] = null; changed(); return; }
        const tmp = resp[+i]; resp[+i] = resp[+s]; resp[+s] = tmp ?? null; changed();
      },
    });
  }

  function refreshPal() {
    $$(".pal-grid button").forEach((b, i) => { b.className = palClass(S.ids[i]) + (i === S.idx ? " cur" : ""); });
    updPalInfo();
  }
  function move(d) {
    if (S.lab) return d > 0 ? hlNext() : null;
    const n = S.idx + d; if (n < 0 || n >= S.ids.length) return;
    S.idx = n; ddPick = null; saveS(); viewQuiz(); scrollTopCard();
  }
  function scrollTopCard() { const c = $("#qcard"); if (c && c.getBoundingClientRect().top < 0) c.scrollIntoView({ block: "start" }); }

  function startTimer() {
    clearInterval(timerH);
    const tick = () => {
      const left = S.deadline - Date.now(), el = $("#timer");
      if (el) { el.textContent = "⏱ " + fmtTime(left); el.classList.toggle("low", left < 5 * 60000); }
      if (left <= 0) { clearInterval(timerH); submit(true); }
    };
    tick(); timerH = setInterval(tick, 1000);
  }

  async function submit(timeUp) {
    if (S.submitted) return;
    if (!timeUp) {
      const un = S.ids.filter((x) => !answered(BY_ID.get(x), S.ans[x])).length;
      const fl = S.flags.length;
      const msg = (un ? `Còn ${un} câu chưa trả lời. ` : "") + (fl ? `${fl} câu đang gắn cờ. ` : "") + "Nộp bài?";
      if (!(await confirmBox(msg)) || S.submitted) return;
    }
    clearInterval(timerH);
    stopLookup();
    S.submitted = true; S.end = Math.min(Date.now(), S.deadline); S.idx = 0;
    S.ids.forEach((x) => { const q = BY_ID.get(x); if (isAuto(q)) record(x, gradeQ(q, A(x)), wrongPicks(q, A(x))); });
    const sum = summary();
    P.exams.push({ t: S.start, total: S.ids.length, correct: sum.c, graded: sum.graded, dur: S.end - S.start, sid: S.start });
    saveP(); saveS();
    if (timeUp) toast("Hết giờ, bài đã được nộp");
    go("result");
  }
  function recalcExam() {
    const e = P.exams.find((x) => x.sid === S.start); if (!e) return;
    const sum = summary(); e.correct = sum.c; e.graded = sum.graded; saveP();
  }
  function summary() {
    const rs = S.ids.map((x) => ({ q: BY_ID.get(x), r: resultOf(BY_ID.get(x)) }));
    const c = rs.filter((x) => x.r === "c").length, w = rs.filter((x) => x.r === "w").length, p = rs.filter((x) => x.r === "p").length;
    return { rs, c, w, p, graded: c + w };
  }

  function finishStudy() {
    stopLookup();
    S.submitted = true; saveS(); go("result");
  }

  /* ---------- result ---------- */
  function viewResult() {
    const sum = summary(), exam = S.mode === "exam";
    const score = pct(sum.c, sum.graded), pass = score >= PASS;
    const doms = [1, 2, 3, 4].map((d) => {
      const r = sum.rs.filter((x) => x.q.domain === d);
      return { d, n: r.length, c: r.filter((x) => x.r === "c").length, w: r.filter((x) => x.r === "w").length, p: r.filter((x) => x.r === "p").length };
    }).filter((x) => x.n);
    const filt = viewResult.f || "all";
    const list = sum.rs.map((x, i) => ({ ...x, i })).filter((x) => filt === "all" || x.r === filt || (filt === "w" && x.r === ""));
    app.innerHTML = `
      <div class="qbar"><a class="btn ghost" href="#/">← Tổng quan</a><b>${esc(S.title)}</b></div>
      <div class="card score">
        <div class="ring" style="--p:${score};--c:${pass ? "var(--ok)" : "var(--bad)"}"><div class="tnum">${score}%</div></div>
        <div>
          <h2 style="margin:0 0 6px">${exam ? (pass ? "Đạt" : "Chưa đạt") : "Kết quả phiên học"} ${exam ? `<span class="pill ${pass ? "ok" : "bad"}">ngưỡng ${PASS}%</span>` : ""}</h2>
          <div class="tnum">${sum.c} đúng · ${sum.w} sai${sum.p ? ` · <b style="color:var(--warn)">${sum.p} câu Hotspot/Kéo thả chưa tự chấm</b>` : ""}</div>
          <div class="muted small tnum">${exam ? `Thời gian làm: ${fmtTime(S.end - S.start)} · ` : ""}Điểm tính trên ${sum.graded}/${S.ids.length} câu đã chấm${exam ? ` · ước tính ${Math.round(score * 10)}/1000` : ""}</div>
          <div class="row" style="margin-top:12px">
            <button class="btn primary" id="rv">Xem lại từng câu</button>
            ${sum.w ? `<button class="btn" id="retryWrong">Làm lại ${sum.w} câu sai</button>` : ""}
            ${wrongIds().length ? `<button class="btn" id="memoWrong">Ghi nhớ ${wrongIds().length} câu sai từ mọi phiên</button>` : ""}
            <a class="btn ghost" href="#/${S.mode}">Phiên mới</a>
          </div>
        </div>
      </div>
      <div class="card"><h3>Theo domain</h3><div class="tbl-wrap"><table>
        <tr><th>Domain</th><th>Số câu</th><th>Đúng</th><th>Sai</th><th>Tỉ lệ</th></tr>
        ${doms.map((x) => `<tr><td>D${x.d}: ${DOMAIN_SHORT[x.d]}</td><td class="tnum">${x.n}</td><td class="tnum">${x.c}</td><td class="tnum">${x.w}${x.p ? ` <span class="muted">(+${x.p} chờ)</span>` : ""}</td>
          <td style="min-width:120px"><div class="bar"><span class="ok" style="width:${pct(x.c, x.n)}%"></span><span class="bad" style="width:${pct(x.w, x.n)}%"></span></div><span class="small tnum">${pct(x.c, x.c + x.w)}%</span></td></tr>`).join("")}
      </table></div></div>
      ${learnResult(sum)}
      <div class="card">
        <div class="row" style="margin-bottom:8px"><h3 style="margin:0">Danh sách câu</h3><span class="spacer"></span>
          ${[["all", "Tất cả"], ["w", "Sai"], ...(sum.p ? [["p", "Chờ tự chấm"]] : []), ["c", "Đúng"]].map(([k, v]) => `<button class="btn ${filt === k ? "on" : ""}" data-f="${k}">${v}</button>`).join("")}</div>
        <div class="tbl-wrap"><table>
          <tr><th>#</th><th>Câu</th><th>Loại</th><th>Kết quả</th></tr>
          ${list.map((x) => `<tr><td class="tnum">${x.i + 1}</td><td><a href="#" data-go="${x.i}">Q${x.q.id}</a> <span class="muted small">${esc(firstLine(x.q))}</span></td><td class="small">${TYPES[x.q.type]}</td>
            <td>${x.r === "c" ? '<span class="pill ok">Đúng</span>' : x.r === "p" ? '<span class="pill warn">Chờ tự chấm</span>' : x.r === "w" ? '<span class="pill bad">Sai</span>' : '<span class="pill">Chưa làm</span>'}</td></tr>`).join("") || `<tr><td colspan="4" class="empty">Không có câu nào</td></tr>`}
        </table></div>
      </div>`;
    $("#rv").onclick = () => { S.idx = (sum.rs.findIndex((x) => x.r === "p" || x.r === "w") + 1 || 1) - 1; reviewMode(); };
    $("#memoWrong")?.addEventListener("click", memoWrong);
    $("#retryWrong")?.addEventListener("click", () => {
      const ids = sum.rs.filter((x) => x.r === "w").map((x) => x.q.id);
      S = { mode: "study", title: `Làm lại câu sai (${ids.length} câu)`, ids, idx: 0, ans: {}, flags: [], start: Date.now(), deadline: 0, submitted: false };
      saveS(); go("quiz");
    });
    $$("[data-f]").forEach((b) => (b.onclick = () => { viewResult.f = b.dataset.f; viewResult(); }));
    $$("[data-go]").forEach((a) => (a.onclick = (e) => { e.preventDefault(); S.idx = +a.dataset.go; reviewMode(); }));
  }
  function reviewMode() {
    saveS(); go("quiz");
  }
  const firstLine = (q) => { const s = q.stem.find((x) => typeof x === "string") || ""; const t = s.split("\n").pop(); return t.length > 110 ? t.slice(0, 107) + "…" : t; };

  async function studyFrom(ids, idx, label = "Tra cứu") {
    if (S && !S.submitted && !(await confirmBox("Bạn đang có một phiên làm dở. Mở phiên mới sẽ bỏ phiên đó. Tiếp tục?"))) return;
    S = { mode: "study", title: `${label} (${ids.length} câu)`, ids, idx: Math.max(0, idx), ans: {}, flags: [], start: Date.now(), deadline: 0, submitted: false };
    saveS(); go("quiz");
  }


  /* ---------- quick checks inside notes ---------- */
  function bindQuizzes(root) {
    $$(".kn-quiz", root).forEach((box) => {
      const items = $$(".qz-item", box);
      const head = $(".qz-head", box);
      const score = () => {
        const done = items.filter((it) => it.classList.contains("done"));
        const ok = done.filter((it) => it.classList.contains("ok")).length;
        let el = $(".qz-score", head);
        if (!el) { el = document.createElement("span"); el.className = "qz-score small"; head.appendChild(el); }
        el.innerHTML = done.length ? `${ok}/${items.length} đúng${done.length === items.length ? ' <button class="btn ghost qz-redo">Làm lại</button>' : ""}` : "";
        const r = $(".qz-redo", el);
        if (r) r.onclick = () => { items.forEach(reset); score(); };
      };
      const reset = (it) => {
        it.classList.remove("done", "ok", "bad");
        const opts = $(".qz-opts", it);
        shuffle([...opts.children]).forEach((b) => { b.className = "qz-opt"; b.disabled = false; opts.appendChild(b); });
        $(".qz-exp", it).hidden = true;
      };
      items.forEach((it) => {
        reset(it);
        $(".qz-opts", it).onclick = (e) => {
          const b = e.target.closest(".qz-opt");
          if (!b || it.classList.contains("done")) return;
          const ok = b.dataset.ok === "1";
          $$(".qz-opt", it).forEach((o) => { o.disabled = true; if (o.dataset.ok === "1") o.classList.add("right"); });
          if (!ok) b.classList.add("wrong");
          it.classList.add("done", ok ? "ok" : "bad");
          const ex = $(".qz-exp", it);
          ex.hidden = false;
          ex.firstElementChild?.classList.contains("qz-verdict") || ex.insertAdjacentHTML("afterbegin", '<b class="qz-verdict"></b> ');
          const v = $(".qz-verdict", ex);
          v.textContent = ok ? "✓ Đúng." : "✗ Chưa đúng.";
          v.className = "qz-verdict " + (ok ? "ok-t" : "bad-t");
          P.quiz[it.dataset.id] = ok ? 1 : 0; saveP();
          score();
        };
      });
    });
  }
  const quizStat = (t) => {
    const ids = Object.keys(P.quiz).filter((k) => k.startsWith(t.id + "-"));
    return { done: ids.length, ok: ids.filter((k) => P.quiz[k]).length };
  };

  /* ---------- side panel: related knowledge next to the question ---------- */
  const KP = { topics: [], cur: null, qid: null, hit: 0 };
  const knAllowed = () => S && !(S.mode === "exam" && !S.submitted);
  function hideKn() { const el = $("#knPanel"); if (el) el.hidden = true; document.body.classList.remove("kp-on"); }
  function closeKn() { prefs.kn = false; savePrefs(); hideKn(); $("#knBtn")?.classList.remove("on"); }
  function openKn(topics, tid, qid, keep) {
    if (LD.open) hideLearn();
    topics = (topics || []).filter((t) => KN_BY.has(t));
    const same = KP.qid === qid && KP.topics.join() === topics.join();
    KP.topics = topics; KP.qid = qid;
    KP.cur = tid && topics.includes(tid) ? tid : topics.includes(KP.cur) ? KP.cur : topics[0] || null;
    if (!same) KP.hit = 0;
    if (!keep || !prefs.kn) { prefs.kn = true; savePrefs(); }
    $("#knBtn")?.classList.add("on");
    renderKn(!keep || !same);
  }
  function renderKn(scrollToHit) {
    const el = $("#knPanel");
    const t = KP.cur && KN_BY.get(KP.cur);
    const tabs = KP.topics.map((id) => `<button class="kp-tab ${id === KP.cur ? "on" : ""}" data-kp-tab="${id}" title="${esc(KN_BY.get(id).title)}">${esc(KN_BY.get(id).title)}</button>`).join("");
    el.innerHTML = `
      <div class="kp-head">
        <strong class="kp-title">📘 Kiến thức liên quan${KP.qid ? ` · Q${KP.qid}` : ""}</strong>
        <button class="icon-btn" data-kp-wide title="Rộng/hẹp">⇔</button>
        ${t ? `<a class="icon-btn" href="#/learn/${t.id}" title="Mở trang chủ đề đầy đủ">↗</a>` : ""}
        <button class="icon-btn" data-kp-close title="Ẩn panel (phím K)" aria-label="Ẩn panel">✕</button>
      </div>
      ${KP.topics.length > 1 ? `<div class="kp-tabs">${tabs}</div>` : ""}
      ${t ? `<div class="kp-tools"><select data-kp-sec><option value="">Đi tới mục…</option>${t.toc.map((h) => `<option value="${h.id}">${esc(h.t)}</option>`).join("")}</select><span class="kp-hits small muted"></span></div>
        <div class="kp-body kn-body"><h2 class="kp-h1">${esc(t.title)}</h2>${t.html.replace(/ id="(s\d+)"/g, ' id="kp-$1"')}</div>`
        : `<div class="kp-body"><p class="muted">Câu này chưa được gắn với chủ đề kiến thức nào.</p><p><a href="#/learn">Xem danh sách chủ đề</a></p></div>`}`;
    el.hidden = false;
    document.body.classList.add("kp-on");
    el.classList.toggle("wide", !!prefs.knWide);
    if (!t) return;
    const body = $(".kp-body", el);
    mountWidgets(body); bindQuizzes(body);
    // Highlight the places in the note that cite this question.
    const hits = [...new Set($$(`.qlink[data-q="${KP.qid}"]`, body).map((a) => a.closest("tr, li, p, .tip, figcaption") || a))];
    hits.forEach((h) => h.classList.add("kp-hit"));
    const info = $(".kp-hits", el);
    const show = (i) => { KP.hit = i; hits[i].scrollIntoView({ block: "center" }); info.querySelector("b").textContent = `${i + 1}/${hits.length}`; };
    if (hits.length) {
      info.innerHTML = `Q${KP.qid} được nhắc ở <b></b> <button class="btn ghost" data-kp-next>Chỗ tiếp →</button>`;
      $("[data-kp-next]", info).onclick = () => show((KP.hit + 1) % hits.length);
      if (scrollToHit) show(Math.min(KP.hit, hits.length - 1)); else info.querySelector("b").textContent = `${KP.hit + 1}/${hits.length}`;
    } else {
      info.textContent = "Câu này liên quan cả chủ đề, không có đoạn riêng.";
      if (scrollToHit) body.scrollTop = 0;
    }
  }
  document.addEventListener("click", (e) => {
    const el = $("#knPanel");
    if (!el || !el.contains(e.target)) return;
    if (e.target.closest("[data-kp-close]")) return closeKn();
    if (e.target.closest("[data-kp-wide]")) { prefs.knWide = !prefs.knWide; savePrefs(); el.classList.toggle("wide", prefs.knWide); return; }
    const tab = e.target.closest("[data-kp-tab]");
    if (tab) { KP.cur = tab.dataset.kpTab; KP.hit = 0; return renderKn(true); }
    const ql = e.target.closest(".qlink");
    if (ql) { e.preventDefault(); toast(`Q${ql.dataset.q} có trong danh sách câu của chủ đề này`); }
  });
  document.addEventListener("change", (e) => {
    const s = e.target.closest("[data-kp-sec]");
    if (s && s.value) { document.getElementById("kp-" + s.value)?.scrollIntoView({ block: "start" }); s.value = ""; }
  });

  /* ---------- Microsoft Learn next to the question, as in the real exam ----------
     Learn cannot be embedded, so it opens in a window placed over the right half of the
     screen (a new tab on phones and inside a sandboxed frame). The dock keeps the search
     box and measures how long each question's lookup takes: S.lu[id] = { n, ms, hit }. */
  const LQ = DATA.learnq || {};
  const LEARN = "https://learn.microsoft.com/en-us/";
  const LK_SLOW = 2 * 60000, LK_MAX = 10 * 60000; // study lookups left running are capped
  const LD = { open: false, sig: "", hist: [], win: null, h: null };
  const learnUrl = (t) => (t.trim() ? `${LEARN}search/?terms=${encodeURIComponent(t.trim())}` : LEARN);
  const learnAllowed = () => S && !S.submitted && S.learn !== false;
  const framed = (() => { try { return window.self !== window.top; } catch { return true; } })();
  const canSplit = () => !framed && innerWidth >= 1100;
  const lkMs = () => (S && S.lk ? Math.min(Math.max(0, Math.min(Date.now(), S.deadline || Infinity) - S.lk.t), S.mode === "exam" ? Infinity : LK_MAX) : 0);
  function startLookup() {
    const id = S.ids[S.idx];
    if (S.lk || !learnAllowed() || showKey(id)) return;
    S.lk = { id, t: Date.now() }; saveS();
  }
  function stopLookup() {
    if (!S || !S.lk) return;
    const { id } = S.lk, ms = lkMs();
    S.lu = S.lu || {};
    const u = (S.lu[id] = S.lu[id] || { n: 0, ms: 0 });
    u.n += 1; u.ms += ms; S.lk = null; saveS();
  }
  const luTotal = () => { const v = Object.values((S && S.lu) || {}); return { n: v.length, ms: v.reduce((a, x) => a + x.ms, 0) }; };
  function hideLearn() {
    stopLookup(); clearInterval(LD.h); LD.open = false; LD.sig = ""; LD.hist = [];
    const el = $("#learnDock"); if (el) el.hidden = true;
    document.body.classList.remove("ld-on", "ld-split");
    $("#learnBtn")?.classList.remove("on");
  }
  function learnStatus() {
    const el = $("#ldStatus"); if (!el || !S) return;
    const id = S.ids[S.idx], on = !!S.lk, u = (S.lu || {})[id], ms = lkMs(), all = luTotal();
    el.className = "ld-status" + (on ? (ms > LK_SLOW ? " slow" : " run") : "");
    $("#ldTxt").textContent = on ? `Đang tra Q${S.lk.id}: ${fmtTime(ms)}${ms > LK_SLOW ? (S.mode === "exam" ? " · quá 2 phút, nên gắn cờ rồi làm câu khác" : " · quá 2 phút") : ""}`
      : showKey(id) ? "Câu này đã có đáp án, không tính giờ tra nữa."
      : u ? `Q${id} đã tra ${fmtTime(u.ms)}` : "Giờ tra bắt đầu tính khi bạn mở Learn.";
    $("#ldDone").hidden = !on;
    $("#ldAll").textContent = all.n ? `Phiên này: đã tra ${all.n} câu, hết ${fmtTime(all.ms)}` : "";
    $("#ldWin").hidden = !(LD.win && !LD.win.closed);
  }
  function openLearn() {
    LD.open = true;
    if (prefs.kn) closeKn(); else hideKn();
    $("#learnBtn")?.classList.add("on");
    renderLearn();
    if (innerWidth >= 1100) $("#ldQ")?.focus();
  }
  function renderLearn() {
    let el = $("#learnDock");
    if (!el) { el = document.createElement("aside"); el.id = "learnDock"; el.className = "kn-panel ld"; el.setAttribute("aria-label", "Microsoft Learn"); document.body.appendChild(el); bindLearn(el); }
    const q = BY_ID.get(S.ids[S.idx]), exam = S.mode === "exam", split = canSplit();
    document.body.classList.add("ld-on"); document.body.classList.toggle("ld-split", split);
    el.hidden = false;
    clearInterval(LD.h); LD.h = setInterval(learnStatus, 1000);
    const sig = `${S.start}-${q.id}`;
    if (LD.sig === sig) return learnStatus();
    LD.sig = sig;
    const hints = [...new Set((q.solRefs || []).map((u) => LQ[u]).filter(Boolean))];
    el.innerHTML = `
      <div class="kp-head"><strong class="kp-title">📖 Microsoft Learn</strong>
        <button class="btn" id="ldWin" hidden title="Cửa sổ Learn bị trang này che thì bấm vào đây">Đưa Learn lên trước</button>
        <button class="icon-btn" id="ldClose" title="Đóng (phím L)" aria-label="Đóng">✕</button></div>
      <div id="ldStatus" class="ld-status"><span id="ldTxt" class="tnum"></span><button class="btn" id="ldDone" hidden>Tra xong</button></div>
      <form class="ld-search" id="ldForm"><input type="search" id="ldQ" placeholder="Từ khóa tiếng Anh, vd: FSLogix Cloud Cache" aria-label="Từ khóa tìm trên Microsoft Learn" autocomplete="off">
        <a class="btn primary" id="ldGo" data-lw href="${LEARN}" target="_blank" rel="noopener">Tìm</a></form>
      <div class="kp-body">
        <p class="small"><a data-lw href="${LEARN}" target="_blank" rel="noopener">Trang chủ Learn</a>${exam ? "" : ` · <a data-lw href="${LEARN}azure/virtual-desktop/" target="_blank" rel="noopener">Tài liệu Azure Virtual Desktop</a> · <a data-lw href="${LEARN}fslogix/" target="_blank" rel="noopener">Tài liệu FSLogix</a>`}</p>
        <div id="ldHist"></div>
        ${exam ? "" : `
          ${hints.length ? `<details class="orig"><summary>💡 Gợi ý từ khóa nên gõ</summary><p class="small muted">Thử tự nghĩ từ khóa trước. Bấm để điền vào ô tìm.</p><div class="chips">${hints.map((h) => `<button class="chip" data-ldq="${esc(h)}">${esc(h)}</button>`).join("")}</div></details>` : ""}
          <div class="label">Kiểm tra trang bạn tìm được</div>
          <form class="ld-search" id="ldChk"><input type="text" inputmode="url" id="ldUrl" placeholder="Dán link learn.microsoft.com vào đây" aria-label="Link trang bạn tìm được" autocomplete="off"><button class="btn">So</button></form>
          <div id="ldRes" class="small" role="status"></div>`}
        <p class="small muted" id="ldAll"></p>
        <details class="orig" ${exam ? "" : "open"}><summary>Quy định khi thi thật</summary><ul class="small">
          <li>Bấm nút Microsoft Learn ở cột bên trái, Learn mở ở nửa phải màn hình. Mở được nhiều tab.</li>
          <li>Đồng hồ vẫn chạy và không được cộng thêm giờ. Chỉ nên tra vài câu cần một chi tiết cụ thể.</li>
          <li>Không vào được Q&amp;A, Practice Assessments, hồ sơ cá nhân và trang ngoài learn.microsoft.com.</li>
          <li>Ctrl+F (Mac: Command+F) dùng được trong trang Learn, không dùng được trong cửa sổ câu hỏi.</li>
          <li>Đóng cửa sổ Learn là mất lịch sử tìm kiếm.</li></ul>
          <p class="small"><a href="${LEARN}credentials/support/exam-duration-exam-experience" target="_blank" rel="noopener">Nguồn: Microsoft, Exam duration and exam experience</a></p></details>
      </div>`;
    learnHist(); learnStatus();
  }
  function learnHist() {
    const el = $("#ldHist"); if (!el) return;
    el.innerHTML = LD.hist.length ? `<div class="label">Đã tìm</div><div class="chips">${LD.hist.map((h) => `<a class="chip" data-lw data-term="${esc(h)}" href="${esc(learnUrl(h))}" target="_blank" rel="noopener">${esc(h)}</a>`).join("")}</div>` : "";
  }
  const learnPath = (s) => {
    try {
      const u = new URL(/^https?:/i.test(s.trim()) ? s.trim() : "https://" + s.trim());
      if (!/^(learn|docs)\.microsoft\.com$/i.test(u.hostname)) return null;
      return u.pathname.toLowerCase().replace(/^\/[a-z]{2}-[a-z]{2}(?=\/|$)/, "").replace(/\/+$/, "") || "/";
    } catch { return null; }
  };
  function learnCheck(raw) {
    const q = BY_ID.get(S.ids[S.idx]), p = learnPath(raw), out = $("#ldRes");
    const say = (cls, t) => { out.className = "small ld-res " + cls; out.textContent = t; };
    if (!raw.trim()) return say("", "");
    if (p === null) return say("bad", "Link này không thuộc learn.microsoft.com. Khi thi thật, trang ngoài Learn bị chặn.");
    if (/^\/answers(\/|$)/.test(p) || /\/practice(\/|$)/.test(p)) return say("bad", "Q&A và Practice Assessments bị chặn khi thi thật. Hãy tìm trong phần tài liệu.");
    if (![...(q.solRefs || []), ...(q.refs || [])].some((u) => learnPath(u) === p))
      return say("warn", "Không trùng trang mà lời giải dẫn. Trang này vẫn có thể đúng, vì Learn có nhiều trang cùng nội dung và có trang đã đổi địa chỉ. Hãy trả lời rồi so với lời giải.");
    const timed = !showKey(q.id);
    stopLookup();
    if (timed) { S.lu = S.lu || {}; (S.lu[q.id] = S.lu[q.id] || { n: 0, ms: 0 }).hit = 1; saveS(); }
    say("ok", `✓ Đúng trang mà lời giải dẫn${timed && S.lu[q.id].ms ? `, mất ${fmtTime(S.lu[q.id].ms)}` : ""}.`);
    learnStatus();
  }
  function bindLearn(el) {
    const setGo = () => { $("#ldGo").href = learnUrl($("#ldQ").value); };
    el.addEventListener("input", (e) => { if (e.target.id === "ldQ") setGo(); });
    el.addEventListener("submit", (e) => { e.preventDefault(); if (e.target.id === "ldForm") { setGo(); $("#ldGo").click(); } else learnCheck($("#ldUrl").value); });
    el.addEventListener("click", (e) => {
      if (e.target.closest("#ldClose")) return hideLearn();
      if (e.target.closest("#ldDone")) { stopLookup(); return learnStatus(); }
      if (e.target.closest("#ldWin")) { LD.win.focus(); return; }
      const h = e.target.closest("[data-ldq]");
      if (h) { $("#ldQ").value = h.dataset.ldq; setGo(); $("#ldQ").focus(); return; }
      const a = e.target.closest("a[data-lw]");
      if (!a) return;
      startLookup();
      const term = a.id === "ldGo" ? $("#ldQ").value.trim() : a.dataset.term || "";
      if (term) LD.hist = [term, ...LD.hist.filter((x) => x !== term)].slice(0, 8);
      if (canSplit()) {
        // cover the dock below its search box, so the question, the timer and the search box stay visible
        const top = Math.round($("#ldForm").getBoundingClientRect().bottom), w = Math.round(innerWidth / 2);
        const f = `popup,width=${w},height=${Math.max(400, innerHeight - top)},left=${Math.round(screenX + outerWidth - w)},top=${Math.round(screenY + outerHeight - innerHeight + top)}`;
        const win = window.open(a.href, "az140learn", f);
        if (win) { e.preventDefault(); LD.win = win; win.focus(); }
      }
      // after the browser has followed the link: this replaces the clicked history chip
      setTimeout(() => { learnHist(); learnStatus(); });
    });
  }
  // answering ends the lookup
  const lkEnd = (e) => { if (S && S.lk && e.target.closest("#qcard .opt, #qcard select, #qcard input, #qcard textarea, #qcard .dd-item, #qcard .dd-slot")) { stopLookup(); learnStatus(); } };
  document.addEventListener("click", lkEnd, true);
  document.addEventListener("change", lkEnd, true);
  document.addEventListener("dragstart", lkEnd, true);

  function learnResult(sum) {
    const rows = sum.rs.map((x, i) => ({ ...x, i, u: (S.lu || {})[x.q.id] })).filter((x) => x.u && x.u.n).sort((a, b) => b.u.ms - a.u.ms);
    if (!rows.length) return "";
    const ms = rows.reduce((a, x) => a + x.u.ms, 0), ok = rows.filter((x) => x.r === "c").length, slow = rows.filter((x) => x.u.ms > LK_SLOW).length;
    const rest = sum.rs.filter((x) => !((S.lu || {})[x.q.id] || {}).n && (x.r === "c" || x.r === "w"));
    const dur = S.mode === "exam" ? S.end - S.start : 0;
    return `<div class="card"><h3>Tra cứu Microsoft Learn</h3>
      <p class="tnum">Tra ${rows.length} câu, hết ${fmtTime(ms)}${dur ? ` (${pct(ms, dur)}% thời gian làm bài)` : ""}, trung bình ${fmtTime(ms / rows.length)} một câu. Đúng ${ok}/${rows.length} câu có tra${rest.length ? `, ${rest.filter((x) => x.r === "c").length}/${rest.length} câu không tra` : ""}.${slow ? ` <b class="bad-t">${slow} câu tra quá 2 phút.</b>` : ""}</p>
      <div class="tbl-wrap"><table><tr><th>Câu</th><th>Giờ tra</th><th>Kết quả</th><th>Từ khóa nên gõ</th></tr>
      ${rows.map((x) => `<tr><td><a href="#" data-go="${x.i}">Q${x.q.id}</a></td><td class="tnum ${x.u.ms > LK_SLOW ? "bad-t" : ""}">${fmtTime(x.u.ms)}</td>
        <td>${x.r === "c" ? '<span class="pill ok">Đúng</span>' : x.r === "w" ? '<span class="pill bad">Sai</span>' : '<span class="pill">Chưa làm</span>'}${x.u.hit ? ' <span class="small muted">tìm đúng trang</span>' : ""}</td>
        <td class="small">${[...new Set((x.q.solRefs || []).map((u) => LQ[u]).filter(Boolean))].map((t) => `<a href="${esc(learnUrl(t))}" target="_blank" rel="noopener">${esc(t)}</a>`).join("<br>")}</td></tr>`).join("")}
      </table></div></div>`;
  }

  /* ---------- flashcards with spaced repetition (Leitner boxes) ---------- */
  const CARDS = DATA.cards || [];
  const DAY = 864e5;
  const BOX_DAYS = [0, 1, 2, 4, 8, 16]; // box 1..5 -> days until next review
  const cardState = (c) => P.cards[c.id];
  const isDue = (c, now = Date.now()) => cardState(c) && cardState(c).due <= now;
  const cardsOf = (tid) => (tid ? CARDS.filter((c) => c.t === tid) : CARDS);
  function cardStats(list) {
    const now = Date.now();
    const seen = list.filter(cardState);
    return { total: list.length, seen: seen.length, due: seen.filter((c) => isDue(c, now)).length, known: seen.filter((c) => cardState(c).b >= 4).length, fresh: list.length - seen.length };
  }
  let CS = null; // card session
  function startCards(tid, mode) {
    const list = cardsOf(tid), now = Date.now();
    const due = list.filter((c) => isDue(c, now)).sort((a, b) => cardState(a).due - cardState(b).due);
    const fresh = list.filter((c) => !cardState(c));
    let q;
    if (mode === "all") q = shuffle(list);
    else q = [...due, ...fresh.slice(0, tid ? fresh.length : 15)];
    CS = { tid, q: q.map((c) => c.id), i: 0, flip: false, ok: 0, again: 0, done: 0 };
    go("cards/" + (tid || "all") + "/run");
  }
  function gradeCard(g) {
    const id = CS.q[CS.i], st = P.cards[id] || { b: 0, n: 0 };
    st.n += 1;
    if (g === 0) { st.b = 1; st.due = Date.now(); CS.again++; CS.q.splice(Math.min(CS.q.length, CS.i + 4), 0, id); }
    else { st.b = Math.min(5, st.b + g); st.due = Date.now() + BOX_DAYS[st.b] * DAY; CS.ok++; }
    P.cards[id] = st; saveP();
    CS.done++; CS.i++; CS.flip = false; CS.pick = null; CS.opts = null;
    viewCards(location.hash.split("/")[2], "run");
  }
  const CARD_BY = new Map(CARDS.map((c) => [c.id, c]));
  function viewCards(tid, run) {
    if (tid === "all") tid = "";
    if (location.hash.endsWith("/run")) run = "run";
    if (run && CS) return viewCardRun();
    const st = cardStats(CARDS);
    const t = tid && KN_BY.get(tid);
    if (t) {
      const s = cardStats(cardsOf(tid));
      app.innerHTML = `
        <p class="crumb small"><a href="#/cards">Thẻ nhớ</a> › ${esc(t.title)}</p>
        <h1>Thẻ nhớ: ${esc(t.title)}</h1>
        <div class="row"><button class="btn primary lg" id="cGo" ${s.due + s.fresh ? "" : "disabled"}>Ôn ${s.due} thẻ đến hạn + ${s.fresh} thẻ mới</button>
          <button class="btn lg" id="cAll">Ôn hết ${s.total} thẻ</button><span class="spacer"></span>${cardModeSeg()}<a class="btn ghost lg" href="#/learn/${t.id}">Đọc ghi chú</a></div>
        <div class="card"><div class="tbl-wrap"><table class="cards-tbl"><tr><th>Mặt trước</th><th>Mặt sau</th><th>Hộp</th></tr>
          ${cardsOf(tid).map((c) => `<tr><td>${c.f}</td><td>${c.b}</td><td class="tnum small">${cardState(c) ? `${cardState(c).b}/5${isDue(c) ? ' <span class="pill warn">đến hạn</span>' : ""}` : '<span class="muted">mới</span>'}</td></tr>`).join("")}
        </table></div></div>`;
      $("#cGo").onclick = () => startCards(tid);
      $("#cAll").onclick = () => startCards(tid, "all");
      bindCardMode(() => viewCards(tid));
      return;
    }
    app.innerHTML = `
      <h1>Thẻ nhớ</h1>
      <p class="muted">${CARDS.length} thẻ cho những con số, tên role, đường dẫn và quy tắc mà đề hay hỏi. Thẻ nào bạn nhớ sẽ giãn dần lịch ôn (1, 2, 4, 8, 16 ngày), thẻ quên sẽ quay lại ngay trong lượt ôn. Tiến độ lưu chung với tiến độ làm bài.</p>
      <div class="grid g4" style="margin-top:16px">
        <div class="card stat"><div class="v tnum" style="color:var(--warn)">${st.due}</div><div class="l">Thẻ đến hạn ôn</div></div>
        <div class="card stat"><div class="v tnum">${st.fresh}</div><div class="l">Thẻ chưa học</div></div>
        <div class="card stat"><div class="v tnum">${st.seen}</div><div class="l">Thẻ đã học</div></div>
        <div class="card stat"><div class="v tnum" style="color:var(--ok)">${st.known}</div><div class="l">Đã thuộc (hộp 4–5)</div></div>
      </div>
      <div class="row" style="margin-top:16px"><span class="small muted">Cách ôn:</span>${cardModeSeg()}</div>
      <div class="row" style="margin-top:12px"><button class="btn primary lg" id="cGo" ${st.due + st.fresh ? "" : "disabled"}>Ôn ngay: ${st.due} đến hạn + ${Math.min(15, st.fresh)} thẻ mới</button></div>
      <h2 class="section-title">Theo chủ đề</h2>
      <div class="card"><div class="tbl-wrap"><table>
        <tr><th>Chủ đề</th><th>Thẻ</th><th>Đã học</th><th>Đến hạn</th><th>Đã thuộc</th><th></th></tr>
        ${KN.map((t) => { const s = cardStats(cardsOf(t.id)); return s.total ? `<tr><td><a href="#/cards/${t.id}">${esc(t.title)}</a></td><td class="tnum">${s.total}</td><td class="tnum">${s.seen}</td><td class="tnum">${s.due ? `<b style="color:var(--warn)">${s.due}</b>` : 0}</td><td class="tnum">${s.known}</td>
          <td><button class="btn" data-ct="${t.id}">Ôn</button></td></tr>` : ""; }).join("")}
      </table></div></div>`;
    $("#cGo").onclick = () => startCards("");
    bindCardMode(() => viewCards(""));
    $$("[data-ct]").forEach((b) => (b.onclick = () => startCards(b.dataset.ct)));
  }
  // Four choices for "pick" mode: the right back plus three backs from other cards, same topic first.
  function cardOptions(c) {
    const pool = (list) => shuffle(list.filter((x) => x.id !== c.id && x.b !== c.b));
    const seen = new Set([c.b]), out = [c];
    for (const x of [...pool(cardsOf(c.t)), ...pool(CARDS)]) {
      if (out.length === 4) break;
      if (!seen.has(x.b)) { seen.add(x.b); out.push(x); }
    }
    return shuffle(out).map((x) => x.id);
  }
  const cardModeSeg = () => `<span class="seg" title="Cách ôn thẻ">${[["flip", "Lật thẻ"], ["pick", "Chọn đáp án"]].map(([k, v]) => `<button class="btn${(prefs.cardMode || "flip") === k ? " on" : ""}" data-cmode="${k}">${v}</button>`).join("")}</span>`;
  const bindCardMode = (after) => $$("[data-cmode]").forEach((b) => (b.onclick = () => { prefs.cardMode = b.dataset.cmode; savePrefs(); after(); }));
  function viewCardRun() {
    const back = CS.tid ? `#/cards/${CS.tid}` : "#/cards";
    if (CS.i >= CS.q.length) {
      app.innerHTML = `<div class="card cards-done"><h1>Xong lượt ôn 🎉</h1>
        <p>${CS.done} lượt ôn: <b class="ok-t">${CS.ok} nhớ</b>, <b class="bad-t">${CS.again} chưa nhớ</b> (đã ôn lại trong lượt).</p>
        <p class="muted">Lần ôn tới theo lịch: thẻ vừa nhớ sẽ quay lại sau 1–16 ngày tùy hộp.</p>
        <div class="row"><a class="btn primary" href="${back}">Về danh sách thẻ</a>${CS.tid ? `<a class="btn" href="#/learn/${CS.tid}">Đọc ghi chú chủ đề</a>` : ""}</div></div>`;
      document.onkeydown = null;
      return;
    }
    const c = CARD_BY.get(CS.q[CS.i]), st = cardState(c), t = KN_BY.get(c.t);
    const pick = prefs.cardMode === "pick";
    if (pick && !CS.opts) CS.opts = cardOptions(c);
    const picked = CS.pick ?? null, done = pick ? picked !== null : CS.flip;
    const ok = pick && picked !== null && CS.opts[picked] === c.id;
    const optCls = (id, i) => (picked === null ? "" : id === c.id ? "right" : i === picked ? "wrong" : "");
    app.innerHTML = `
      <div class="qbar"><a class="btn ghost" href="${back}">← Thẻ nhớ</a><b>${CS.tid ? esc(KN_BY.get(CS.tid).title) : "Ôn thẻ"}</b><span class="spacer"></span>${cardModeSeg()}<span class="muted tnum">${CS.i + 1}/${CS.q.length}</span></div>
      <div class="kn-bar" style="margin-bottom:14px"><i style="width:${pct(CS.i, CS.q.length)}%"></i></div>
      <div class="fcard ${done ? "flip" : ""}" id="fcard" tabindex="0">
        <div class="small muted">${esc(t.title)} · ${st ? `hộp ${st.b}/5` : "thẻ mới"}</div>
        <div class="fc-front">${c.f}</div>
        ${pick ? `<div class="fc-opts">${CS.opts.map((id, i) => `<button class="qz-opt fc-opt ${optCls(id, i)}" data-pick="${i}" ${picked !== null ? "disabled" : ""}><kbd>${i + 1}</kbd><span>${CARD_BY.get(id).b}</span></button>`).join("")}</div>
            ${picked !== null ? `<div class="small ${ok ? "ok-t" : "bad-t"}"><b>${ok ? "✓ Đúng." : "✗ Chưa đúng."}</b>${ok ? "" : " Thẻ này sẽ quay lại sau vài thẻ nữa."}</div>` : ""}`
          : CS.flip ? `<div class="fc-back">${c.b}</div>` : `<div class="muted small">Tự nhớ câu trả lời trong đầu, rồi lật thẻ để so.</div>`}
      </div>
      <div class="row fc-actions">${pick
        ? (picked === null ? `<span class="muted small">Bấm vào đáp án hoặc phím <kbd>1</kbd>–<kbd>${CS.opts.length}</kbd></span>`
          : ok ? `<button class="btn lg ok-b" data-g="1">Tiếp <kbd>Enter</kbd></button><button class="btn lg" data-g="2">Quá dễ <kbd>3</kbd></button>`
          : `<button class="btn lg primary" data-g="0">Tiếp <kbd>Enter</kbd></button>`)
        : CS.flip
        ? `<button class="btn lg bad-b" data-g="0">✗ Chưa nhớ <kbd>1</kbd></button><button class="btn lg ok-b" data-g="1">✓ Nhớ <kbd>2</kbd></button><button class="btn lg" data-g="2">Quá dễ <kbd>3</kbd></button>`
        : `<button class="btn primary lg" id="flip">Lật thẻ <kbd>Space</kbd></button>`}</div>`;
    bindCardMode(viewCardRun);
    const flip = () => { CS.flip = true; viewCardRun(); };
    const choose = (i) => { if (CS.pick == null && CS.opts[i]) { CS.pick = i; viewCardRun(); } };
    $("#flip") && ($("#flip").onclick = flip);
    $("#fcard").onclick = (e) => { const b = e.target.closest("[data-pick]"); if (b) return choose(+b.dataset.pick); if (!pick && !CS.flip) flip(); };
    $$("[data-g]").forEach((b) => (b.onclick = () => gradeCard(+b.dataset.g)));
    document.onkeydown = (e) => {
      if (!location.hash.startsWith("#/cards") || e.metaKey || e.ctrlKey || e.altKey) return;
      if (pick) {
        if (picked === null && /^[1-4]$/.test(e.key)) { e.preventDefault(); return choose(+e.key - 1); }
        if (picked !== null && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); return gradeCard(ok ? 1 : 0); }
        if (picked !== null && ok && e.key === "3") { e.preventDefault(); return gradeCard(2); }
        return;
      }
      if (!CS.flip && (e.key === " " || e.key === "Enter")) { e.preventDefault(); return flip(); }
      if (CS.flip && /^[123]$/.test(e.key)) { e.preventDefault(); return gradeCard(+e.key - 1); }
    };
  }

  /* ---------- lab: thứ tự & quy trình ---------- */
  const SEQ = DATA.seq || { procs: [], qids: [] };
  const PROC_BY = new Map(SEQ.procs.map((p) => [p.id, p]));
  let LB = null;
  const labStat = (pid) => (P.lab || {})[pid];
  const labItem = (p, k) => (k[0] === "s" ? p.steps[+k.slice(1)] : p.wrong[+k.slice(1)]);
  const labVi = () => prefs.labVi !== false;
  const labTxt = (p, k) => { const it = labItem(p, k); return `${esc(it.t)}${labVi() ? `<div class="tr">${esc(it.vi)}</div>` : ""}`; };
  // a step is in the right place when every step it depends on is already placed before it
  const labReady = (p, j, before) => p.steps[j].after.every((a) => before.includes("s" + a));
  function labRecord(pid, pct) {
    P.lab = P.lab || {};
    const s = (P.lab[pid] = P.lab[pid] || { best: 0, n: 0 });
    s.n++; s.last = pct; s.best = Math.max(s.best, pct); s.t = Date.now(); saveP();
  }
  function labStart(pid, mode) {
    const p = PROC_BY.get(pid);
    const keys = [...p.steps.map((_, i) => "s" + i), ...p.wrong.map((_, i) => "w" + i)];
    LB = { pid, mode, pool: shuffle(keys), resp: p.steps.map(() => null), pick: null, checked: false, done: [], miss: 0, bad: [], msg: null };
    if (mode === "step") labNextOpts(p);
  }
  function labNextOpts(p) {
    const left = p.steps.map((_, i) => i).filter((i) => !LB.done.includes("s" + i));
    const ready = left.filter((i) => labReady(p, i, LB.done));
    const notReady = left.filter((i) => !ready.includes(i)).map((i) => "s" + i);
    const right = "s" + shuffle(ready)[0];
    const decoys = shuffle([...notReady, ...p.wrong.map((_, i) => "w" + i)]).slice(0, 3);
    LB.opts = shuffle([right, ...decoys]); LB.bad = [];
  }

  /* ---------- lab: repeated mistakes (#/hardlab) ----------
     Every question comes back, options reshuffled, until it is answered right HL_REPS times in a row.
     The question itself is shown by the study screen (viewQuiz) through a session of its own (HL.S). Kept apart from the normal statistics (P.hlab: r = current run of right answers). */
  let HL = null;
  const HL_REPS = 3;
  const hlStat = (id) => (P.hlab || {})[id];
  const hlRun = (id) => hlStat(id)?.r || 0;
  // run inside the round on screen: "Luyện ghi nhớ" (#/memo) counts by itself, so it never resets what the labs remember
  const hlCur = (id) => (HL.runs ? HL.runs[id] || 0 : hlRun(id));
  // how many unfinished questions take turns; a new one joins when one is finished.
  // 0 = the box is empty: the gap grows by itself (4 questions after the first right answer, 8 after the second)
  const hlWin = () => (+prefs.hlw > 0 ? Math.min(50, Math.max(2, Math.round(+prefs.hlw))) : 0);
  const hlWinBox = () => `<div class="row"><input type="number" id="hlWin" min="2" max="50" value="${hlWin() || ""}" placeholder="Tự động" style="width:112px" aria-label="Số câu xoay vòng"><span class="muted small">Để trống = tự thay đổi: câu đúng quay lại sau 4 rồi 8 câu khác. Nhập số = đúng chừng đó câu lặp lại xen kẽ.</span></div>`;
  const bindWin = () => { const el = $("#hlWin"); if (el) el.onchange = () => { prefs.hlw = +el.value; prefs.hlw = hlWin(); el.value = prefs.hlw || ""; savePrefs(); }; };
  // the current question with its options reshuffled
  function hlLoad() {
    const id = HL.queue[0], q = BY_ID.get(id);
    const mix = (list) => (list.length === 2 && list.includes("Yes") ? list : shuffle(list));
    const c = Object.assign({}, q, { options: q.type === "YESNO" ? q.options : shuffle(q.options) });
    if (q.ix) {
      c.ix = Object.assign({}, q.ix);
      if (q.ix.pool) c.ix.pool = shuffle(q.ix.pool);
      if (q.ix.options) c.ix.options = shuffle(q.ix.options);
      if (q.ix.items) c.ix.items = q.ix.items.map((it) => (it.options ? Object.assign({}, it, { options: mix(it.options) }) : it));
    }
    HL.S = HL.S || { lab: HL.lab, mode: "study", title: HL_NAME[HL.lab], ids: HL.ids, flags: [], start: Date.now(), deadline: 0, submitted: false };
    Object.assign(HL.S, { idx: HL.ids.indexOf(id), q: c, ans: {} }); ddPick = null;
  }
  function hlShow() {
    if (!HL.queue.length) return viewHardEnd();
    S0 = S; S = HL.S; viewQuiz();
  }
  const hlKnown = () => HL.n - HL.queue.length + (hlCur(HL.queue[0]) >= HL_REPS ? 1 : 0);
  const hlNote = (id, r) => `<p class="small muted">${r !== "c" ? "Câu này sẽ sớm quay lại và đếm lại từ đầu." : hlCur(id) >= HL_REPS ? `Bạn đã đúng ${HL_REPS} lần liên tiếp, câu này xong.` : `Còn ${HL_REPS - hlCur(id)} lần đúng nữa là xong câu này.`}</p>`;
  // the round in progress of each lab, so it survives leaving the page: P.hlrun[lab] = { queue, n, tries, bad }
  const hlSaved = (lab) => { const r = (P.hlrun || {})[lab]; return r && r.queue.length && r.queue.every((id) => BY_ID.has(id)) ? r : null; };
  function hlSave(queue) {
    if (HL.solo) return; // one question picked from the list must not replace the round
    P.hlrun = P.hlrun || {};
    if (queue.length) P.hlrun[HL.lab] = { queue, ids: HL.ids, n: HL.n, tries: HL.tries, bad: HL.bad, runs: HL.runs }; else delete P.hlrun[HL.lab];
    saveP();
  }
  function hlResume(lab) { HL = Object.assign({ lab }, JSON.parse(JSON.stringify(hlSaved(lab)))); HL.ids = HL.ids || HL.queue.slice(); hlLoad(); go(lab + "/go"); }
  async function hlNew(ids, lab) { if (!hlSaved(lab) || (await confirmBox("Bắt đầu lượt mới sẽ bỏ lượt đang làm dở." + (lab === "memo" ? "" : " Số lần đúng của từng câu vẫn được giữ.") + " Tiếp tục?"))) hlStart(ids, lab); }
  // the bar moves with every right answer, not only when a question is finished
  const hlPct = (ids) => pct(ids.reduce((n, id) => n + Math.min(hlRun(id), HL_REPS), 0), ids.length * HL_REPS);
  function hlCount(ids) {
    const known = ids.filter((id) => hlRun(id) >= HL_REPS).length, going = ids.filter((id) => hlStat(id) && hlRun(id) < HL_REPS).length;
    return `<b>${known}/${ids.length}</b> câu đã nhớ${going ? ` · <b>${going}</b> câu đang luyện` : ""}<div class="bar" style="margin:6px 0;max-width:320px"><span class="ok" style="width:${hlPct(ids)}%"></span></div>`;
  }
  function hlResumeCard(lab) {
    const r = hlSaved(lab);
    return r ? `<div class="card row" style="border-color:var(--accent)"><div><b>Bạn đang luyện dở:</b> ${HL_NAME[lab]} · đã nhớ ${r.n - r.queue.length}/${r.n} câu, đã trả lời ${r.tries} lượt</div><span class="spacer"></span><button class="btn primary" data-hlr="${lab}">Tiếp tục</button></div>` : "";
  }
  const bindResume = () => $$("[data-hlr]").forEach((b) => (b.onclick = () => hlResume(b.dataset.hlr)));
  function hlStart(ids, lab = "hardlab", solo = false) {
    HL = { lab, solo, ids: ids.slice(), queue: ids.slice(), n: ids.length, tries: 0, bad: {} };
    if (lab === "memo") HL.runs = {};
    else ids.forEach((id) => { if (hlRun(id) >= HL_REPS) P.hlab[id].r = 0; }); // practise a remembered question again
    hlSave(HL.queue);
    hlLoad(); go(lab + "/go");
  }
  function hlCheck(id, ok) {
    HL.tries++;
    if (!ok) HL.bad[id] = (HL.bad[id] || 0) + 1;
    if (HL.runs) HL.runs[id] = ok ? hlCur(id) + 1 : 0;
    else {
      P.hlab = P.hlab || {};
      const s = P.hlab[id] || { n: 0, ok: 0 };
      s.n++; if (ok) s.ok++;
      s.r = ok ? (s.r || 0) + 1 : 0; s.last = ok ? "c" : "w"; s.t = Date.now(); P.hlab[id] = s; saveP();
    }
    const st = stat(id);
    if (st && (!ok || hlCur(id) >= HL_REPS)) { if (ok) st.m = Date.now(); else delete st.m; saveP(); }
    hlSave(hlAfter()); // leaving now continues with the next question
  }
  // put the question back: soon after a miss, else behind the others of its group (the first hlWin() of the queue), or further away each time when no number is set
  function hlAfter() {
    const [id, ...queue] = HL.queue, r = hlCur(id), w = hlWin();
    if (r < HL_REPS) queue.splice(!r ? (w === 2 ? 1 : 2) : w ? w - 1 : r * 4, 0, id);
    return queue;
  }
  function hlNext() {
    if (showKey(HL.queue[0])) HL.queue = hlAfter();
    else if (HL.queue.length > 1) { const [id, ...queue] = HL.queue; queue.splice(hlWin() ? hlWin() - 1 : 4, 0, id); HL.queue = queue; hlSave(queue); } // skipped: comes back later
    else return toast("Đây là câu cuối cùng của lượt");
    if (!HL.queue.length) return route();
    hlLoad(); viewQuiz(); scrollTopCard();
  }
  // a question picked from the list beside the question comes first, the others keep their order
  function hlJump(id) {
    if (hlCur(id) >= HL_REPS) return toast("Câu này đã nhớ trong lượt này");
    if (showKey(HL.queue[0])) HL.queue = hlAfter();
    else if (HL.queue[0] === id) return;
    HL.queue = [id, ...HL.queue.filter((x) => x !== id)]; hlSave(HL.queue);
    hlLoad(); viewQuiz(); scrollTopCard();
  }

  const HL_NAME = { hardlab: "Lab câu hay sai", restlab: "Lab các câu còn lại", memo: "Luyện ghi nhớ" };
  const memoWrong = () => { const ids = wrongIds(); if (ids.length) hlNew(shuffle(ids), "memo"); };
  // the same drill for the questions chosen on the Học page
  function viewMemo(arg) {
    if (arg === "go" && HL && HL.lab === "memo") return hlShow();
    if (arg === "go" && hlSaved("memo")) return hlResume("memo"); // page reloaded in the middle of a round
    HL = null; location.replace("#/study");
  }
  const hlPool = () => { const hard = hardIds(); return hard.length ? hard : lastWrong(); };
  const hlPill = (id) => (hlStat(id) ? `<span class="pill ${hlRun(id) >= HL_REPS ? "ok" : "warn"}">${hlRun(id) >= HL_REPS ? "Lab: đã nhớ" : `Lab: ${hlRun(id)}/${HL_REPS}`}</span>` : "");

  /* Same drill for every question outside the "Câu hay sai" lab (#/restlab), a small round at a time */
  const rlPrefs = () => Object.assign({ d: 0, n: 10 }, prefs.rest);
  function rlIds(d) { const skip = new Set(hlPool()); return QS.filter((q) => !skip.has(q.id) && (!d || q.domain === d)).map((q) => q.id); }
  // next round: questions already started, then ones last answered wrong, then the rest;
  // when all are remembered, the ones practised longest ago
  function rlNext() {
    const { d, n } = rlPrefs(), ids = rlIds(d), todo = ids.filter((id) => hlRun(id) < HL_REPS);
    const rank = (id) => (hlStat(id) ? 0 : stat(id)?.last === "w" ? 1 : 2);
    return (todo.length ? todo.sort((a, b) => rank(a) - rank(b) || a - b) : ids.sort((a, b) => hlStat(a).t - hlStat(b).t)).slice(0, n);
  }
  function viewRestLab(arg) {
    if (arg === "go" && HL && HL.lab === "restlab") return hlShow();
    if (arg === "go" && hlSaved("restlab")) return hlResume("restlab"); // page reloaded in the middle of a round
    HL = null;
    const { d, n } = rlPrefs(), all = rlIds(0), ids = rlIds(d), next = rlNext();
    const known = (l) => l.filter((id) => hlRun(id) >= HL_REPS).length;
    const over = ids.length > 0 && known(ids) === ids.length;
    const set = (o) => { prefs.rest = Object.assign(rlPrefs(), o); savePrefs(); const y = scrollY; viewRestLab(); scrollTo(0, y); };
    const chip = (k, v, on, t) => `<button class="btn${on ? " on" : ""}" data-${k}="${v}" aria-pressed="${on}">${t}</button>`;
    app.innerHTML = `
      <p class="crumb small"><a href="#/lab">Lab</a> › Các câu còn lại</p>
      <h1>Lab các câu còn lại</h1>
      <p class="muted">Cách luyện giống <a href="#/hardlab">Lab câu hay sai</a>: mỗi câu quay lại cho đến khi bạn <b>đúng ${HL_REPS} lần liên tiếp</b>. Lab này gồm mọi câu không nằm trong lab kia, chia thành từng lượt ngắn. Nghỉ giữa chừng thì lượt sau làm tiếp các câu đang dở trước.</p>
      ${hlResumeCard("restlab")}
      <div class="card">
        <div>${hlCount(all)}</div>
        <div class="label" style="margin-top:14px">Domain</div>
        <div class="row">${[0, 1, 2, 3, 4].map((x) => { const l = rlIds(x); return chip("rd", x, d === x, `${x ? `D${x}: ${DOMAIN_SHORT[x]}` : "Tất cả"} <span class="muted small tnum">${known(l)}/${l.length}</span>`); }).join("")}</div>
        <div class="label" style="margin-top:14px">Số câu mỗi lượt</div>
        <div class="row">${[5, 10, 20, 50].map((x) => chip("rn", x, n === x, x)).join("")}</div>
        <div class="label" style="margin-top:14px">Số câu xoay vòng</div>${hlWinBox()}
        <div class="row" style="margin-top:16px"><button class="btn ${hlSaved("restlab") ? "" : "primary"} lg" id="rlGo" ${next.length ? "" : "disabled"}>${over ? `Ôn lại ${next.length} câu lâu chưa luyện` : `Luyện ${next.length} câu tiếp theo`}</button></div>
      </div>
      <details class="card kn-qs"><summary>Danh sách ${ids.length} câu</summary><ul class="hard-list">${ids.map((id) => `<li><a href="#" data-hl="${id}">Q${id}</a> ${hlPill(id)} <span class="small">${esc(firstLine(BY_ID.get(id)))}</span></li>`).join("")}</ul></details>`;
    bindResume(); bindWin();
    $("#rlGo").onclick = () => hlNew(rlNext(), "restlab");
    $$("[data-rd]").forEach((b) => (b.onclick = () => set({ d: +b.dataset.rd })));
    $$("[data-rn]").forEach((b) => (b.onclick = () => set({ n: +b.dataset.rn })));
    $$("[data-hl]").forEach((b) => (b.onclick = (ev) => { ev.preventDefault(); hlStart([+b.dataset.hl], "restlab", true); }));
  }

  function viewHardLab(arg) {
    if (arg === "go" && HL && HL.lab === "hardlab") return hlShow();
    if (arg === "go" && hlSaved("hardlab")) return hlResume("hardlab"); // page reloaded in the middle of a round
    HL = null;
    const hard = hardIds(), ids = hlPool();
    const todo = ids.filter((id) => hlRun(id) < HL_REPS);
    app.innerHTML = `
      <p class="crumb small"><a href="#/lab">Lab</a> › Câu hay sai</p>
      <h1>Lab câu hay sai</h1>
      <p class="muted">Mỗi câu quay lại nhiều lần, xen kẽ với các câu khác, cho đến khi bạn <b>đúng ${HL_REPS} lần liên tiếp</b>. Sai thì đếm lại từ đầu. Đáp án đổi vị trí mỗi lần, để bạn nhớ nội dung chứ không nhớ chữ cái.</p>
      ${!ids.length ? `<div class="card empty">Chưa có câu nào để luyện. Lab lấy những câu bạn sai từ 3 lần trở lên và đúng dưới một nửa.</div>` : `
      ${hlResumeCard("hardlab")}
      <div class="card row"><div>${hlCount(ids)}
          <div class="small muted">${hard.length ? "Câu sai từ 3 lần trở lên và đúng dưới một nửa, sai nhiều nhất đứng trước." : "Chưa có câu nào sai từ 3 lần, nên lab dùng các câu sai ở lần làm gần nhất."}</div></div>
        <span class="spacer"></span>
        ${todo.length && todo.length < ids.length ? `<button class="btn ${hlSaved("hardlab") ? "" : "primary"}" id="hlTodo">Luyện ${todo.length} câu chưa nhớ</button>` : ""}
        <button class="btn ${hlSaved("hardlab") || (todo.length && todo.length < ids.length) ? "" : "primary"}" id="hlAll">Luyện ${ids.length} câu</button>
        <div style="flex-basis:100%"><div class="label">Số câu xoay vòng</div>${hlWinBox()}</div></div>
      <div class="card"><ul class="hard-list">${ids.map((id) => { const q = BY_ID.get(id), tp = topPick(q); return `<li><a href="#" data-hl="${id}">Q${id}</a> <span class="pill bad tnum">đúng ${stat(id).c}/${stat(id).n}</span>
        ${hlPill(id)} <span class="small">${esc(firstLine(q))}</span>${tp ? `<div class="small muted">${tp}</div>` : ""}</li>`; }).join("")}</ul></div>`}`;
    bindResume(); bindWin();
    if ($("#hlAll")) $("#hlAll").onclick = () => hlNew(ids, "hardlab");
    if ($("#hlTodo")) $("#hlTodo").onclick = () => hlNew(todo, "hardlab");
    $$("[data-hl]").forEach((b) => (b.onclick = (e) => { e.preventDefault(); hlStart([+b.dataset.hl], "hardlab", true); }));
  }

  function viewHardEnd() {
    const rest = HL.lab === "restlab", memo = HL.lab === "memo";
    const bad = Object.entries(HL.bad).sort((x, y) => y[1] - x[1]);
    app.innerHTML = `
      <p class="crumb small"><a href="#/${HL.lab}">${HL_NAME[HL.lab]}</a> › Kết quả</p>
      <h1>Xong lượt luyện</h1>
      <div class="card"><p>Bạn đã đúng ${HL_REPS} lần liên tiếp ở cả <b>${HL.n}</b> câu, sau ${HL.tries} lượt trả lời.</p>
        ${bad.length ? `<p>Câu còn sai trong lượt này: ${bad.map(([id, n]) => `Q${id} (${n} lần)`).join(", ")}</p>` : ""}
        ${memo ? `<p>${wrongIds().length ? `Còn <b>${wrongIds().length}</b> câu sai cần ôn.` : "Không còn câu sai nào cần ôn."}</p>` : ""}
        <p class="small muted">Kết quả luyện không tính vào số lần làm và số lần đúng.${rest || memo ? "" : " Muốn câu ra khỏi danh sách, hãy làm lại ở chế độ Học hoặc Thi thử."}</p>
        <div class="row">${rest ? `<button class="btn primary" id="rlMore">Luyện ${rlNext().length} câu tiếp theo</button>` : ""}<a class="btn ${rest ? "" : "primary"}" href="#/${HL.lab}">${memo ? "Về phần Học" : "Về danh sách"}</a></div></div>`;
    if (rest) $("#rlMore").onclick = () => hlStart(rlNext(), "restlab");
  }

  function viewLab(arg) {
    if (arg && PROC_BY.has(arg)) {
      if (!LB || LB.pid !== arg) labStart(arg, prefs.labMode || "sort");
      return viewLabDrill(PROC_BY.get(arg));
    }
    LB = null;
    const done = SEQ.procs.filter((p) => labStat(p.id)?.best === 100).length;
    const groups = KN.map((t) => ({ t, ps: SEQ.procs.filter((p) => p.topic === t.id) })).filter((g) => g.ps.length);
    const todo = SEQ.procs.filter((p) => labStat(p.id)?.best !== 100);
    app.innerHTML = `
      <h1>Lab: Thứ tự &amp; quy trình</h1>
      ${DATA.idlab ? `<p class="small">Xem thêm: <a href="#/idlab">Lab danh tính, join domain &amp; Conditional Access</a>${DATA.ctllab ? ` · <a href="#/ctllab">Lab phân biệt RDP Properties, NSG, Policy &amp; Conditional Access</a>` : ""}</p>` : ""}
      <p class="muted">Các câu "Which actions should you perform in sequence?" và "What should you do first?" chỉ dễ khi bạn nhớ quy trình. Mỗi bài lab là một quy trình hay ra trong đề: kéo các bước vào đúng thứ tự, có cả những bước gây nhiễu không thuộc quy trình. Sau khi kiểm tra, mỗi bước đều có lý do vì sao nó đứng ở đó.</p>
      <div class="card row">
        <div><b>${done}/${SEQ.procs.length}</b> quy trình đã làm đúng hoàn toàn<div class="bar" style="margin-top:6px;width:220px"><span class="ok" style="width:${pct(done, SEQ.procs.length)}%"></span></div></div>
        <span class="spacer"></span>
        ${todo.length ? `<button class="btn primary" id="labRand">Làm một bài chưa thuộc</button>` : ""}
        <button class="btn" id="labQs">Luyện ${SEQ.qids.length} câu thứ tự trong đề</button>
        <a class="btn" href="#/hardlab">Lab câu hay sai (${hardIds().length})</a>
        <a class="btn" href="#/restlab">Lab các câu còn lại (${rlIds(0).length})</a>
      </div>
      ${groups.map((g) => `<h2 class="section-title">${esc(g.t.title)}</h2>
        <div class="kn-grid">${g.ps.map((p) => { const s = labStat(p.id);
          return `<a class="card kn-card lab-card" href="#/lab/${p.id}"><b>${esc(p.title)}</b>
            <span class="small muted">${p.steps.length} bước · ${p.wrong.length} bẫy · ${p.qids.map((i) => "Q" + i).join(", ")}</span>
            <span class="small">${s ? (s.best === 100 ? '<span class="badge ok">✓ Đã thuộc</span>' : `<span class="badge">Tốt nhất ${s.best}%</span>`) : '<span class="badge">Chưa làm</span>'}</span></a>`; }).join("")}</div>`).join("")}`;
    $("#labQs").onclick = () => startSession("study", Object.assign(defaultCfg("study"), { ids: SEQ.qids, source: "seq" }));
    if ($("#labRand")) $("#labRand").onclick = () => go("lab/" + shuffle(todo)[0].id);
  }

  function viewLabDrill(p) {
    const i = SEQ.procs.indexOf(p), next = SEQ.procs[(i + 1) % SEQ.procs.length];
    const t = KN.find((k) => k.id === p.topic);
    app.innerHTML = `
      <p class="crumb small"><a href="#/lab">Lab thứ tự</a> › ${i + 1}/${SEQ.procs.length}</p>
      <h1>${esc(p.title)}</h1>
      <div class="card lab-goal"><div class="label">Tình huống</div><p>${esc(p.goal)}</p>
        <p class="small muted">Sắp xếp <b>${p.steps.length} bước</b> theo thứ tự. Có ${p.wrong.length} lựa chọn không thuộc quy trình.</p></div>
      <div class="row lab-bar">
        <div class="seg">${[["sort", "Kéo thả cả quy trình"], ["step", "Chọn từng bước"]].map(([k, v]) => `<button class="${LB.mode === k ? "on" : ""}" data-lm="${k}">${v}</button>`).join("")}</div>
        <span class="spacer"></span>
        <label class="chip"><input type="checkbox" id="labVi" ${labVi() ? "checked" : ""}> Tiếng Việt</label>
      </div>
      <div id="labBody">${LB.mode === "sort" ? labSortHtml(p) : labStepHtml(p)}</div>
      ${LB.checked || (LB.mode === "step" && LB.done.length === p.steps.length) ? labExplain(p) : ""}
      <div class="row" style="margin-top:16px">
        <button class="btn" id="labAgain">Làm lại (xáo trộn)</button>
        ${t ? `<a class="btn ghost" href="#/learn/${t.id}">Đọc chủ đề: ${esc(t.title)}</a>` : ""}
        <span class="spacer"></span>
        <a class="btn primary" href="#/lab/${next.id}">Bài tiếp: ${esc(next.title)} →</a>
      </div>`;
    $$("[data-lm]").forEach((b) => (b.onclick = () => { prefs.labMode = b.dataset.lm; savePrefs(); labStart(p.id, b.dataset.lm); viewLabDrill(p); }));
    $("#labVi").onchange = (e) => { prefs.labVi = e.target.checked; savePrefs(); viewLabDrill(p); };
    $("#labAgain").onclick = () => { labStart(p.id, LB.mode); viewLabDrill(p); };
    $$("[data-labq]").forEach((b) => (b.onclick = () => startSession("study", Object.assign(defaultCfg("study"), { ids: p.qids, source: "seq" }))));
    if (LB.mode === "sort") bindLabSort(p); else bindLabStep(p);
  }

  function labGrade(p) {
    return LB.resp.map((k, i) => !!k && k[0] === "s" && labReady(p, +k.slice(1), LB.resp.slice(0, i)));
  }
  function labSortHtml(p) {
    const used = new Set(LB.resp.filter(Boolean));
    const g = LB.checked ? labGrade(p) : null;
    const nOk = g ? g.filter(Boolean).length : 0;
    const why = (k, i) => {
      if (!g) return "";
      if (!k) return `<div class="lab-why bad">Bỏ trống.</div>`;
      const it = labItem(p, k);
      if (k[0] === "w") return `<div class="lab-why bad">✗ Không thuộc quy trình: ${esc(it.why)}</div>`;
      if (g[i]) return `<div class="lab-why ok">✓ ${esc(it.why)}</div>`;
      const need = it.after.filter((a) => !LB.resp.slice(0, i).includes("s" + a)).map((a) => `"${esc(p.steps[a].vi)}"`);
      return `<div class="lab-why bad">✗ Quá sớm: phải làm sau ${need.join(", ")}.</div>`;
    };
    return `${g ? `<div class="card lab-score ${nOk === p.steps.length ? "ok" : "bad"}"><b>${nOk === p.steps.length ? "Chính xác!" : `Đúng ${nOk}/${p.steps.length} vị trí`}</b>
        ${nOk === p.steps.length ? " Bạn đã nắm quy trình này." : " Xem lý do dưới từng ô, rồi bấm Làm lại để thử thêm."}</div>` : ""}
      <div class="dd lab-dd${g ? " locked" : ""}">
      <div class="dd-pool"><div class="label">Các bước (có bước gây nhiễu)</div>
        ${LB.pool.map((k) => { const isWrong = g && k[0] === "w";
          return `<div class="dd-item${used.has(k) ? " used" : ""}${LB.pick === k ? " picked" : ""}${isWrong && !used.has(k) ? " trap" : ""}" ${g ? "" : 'tabindex="0"'} data-k="${k}">${labTxt(p, k)}</div>`; }).join("")}</div>
      <div class="dd-area"><div class="label">Thứ tự thực hiện</div>
        ${LB.resp.map((k, i) => `<div class="dd-row"><span class="dd-label">Bước ${i + 1}</span>
          <div class="dd-slot${k ? " filled" : ""}${g ? (g[i] ? " right" : " wrong") : ""}" data-s="${i}">${k ? `<div>${labTxt(p, k)}</div>` : '<span class="muted">Kéo vào đây</span>'}</div>${why(k, i)}</div>`).join("")}
        ${g ? "" : `<div class="small muted">Kéo thả, hoặc bấm một bước rồi bấm vào ô. Bấm ô đã điền để bỏ ra.</div>
          <button class="btn primary" id="labCheck" ${LB.resp.every(Boolean) ? "" : "disabled"}>Kiểm tra</button>`}</div>
      </div>`;
  }
  function bindLabSort(p) {
    if (LB.checked) return;
    const re = () => viewLabDrill(p);
    const place = (k, i) => { LB.resp = LB.resp.map((v) => (v === k ? null : v)); LB.resp[i] = k; LB.pick = null; re(); };
    $$(".lab-dd .dd-item").forEach((el) => {
      const k = el.dataset.k;
      el.onclick = () => {
        if (el.classList.contains("used")) return;
        // tapping a step with no slot chosen fills the first empty slot
        if (LB.pick === k) { const e = LB.resp.indexOf(null); if (e >= 0) return place(k, e); }
        LB.pick = LB.pick === k ? null : k; re();
      };
      el.onkeydown = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); el.click(); } };
    });
    $$(".lab-dd .dd-slot").forEach((el) => {
      const i = +el.dataset.s;
      el.onclick = () => { if (LB.pick) place(LB.pick, i); else if (LB.resp[i]) { LB.resp[i] = null; re(); } };
    });
    ptrDrag($(".lab-dd"), {
      items: ".dd-item:not(.used), .dd-slot.filled",
      targets: ".dd-slot, .dd-pool",
      drop: (src, t) => {
        const s = src.dataset.s, i = t.dataset.s;
        if (s === undefined) { if (i !== undefined) place(src.dataset.k, +i); return; }
        if (i === undefined) { LB.resp[+s] = null; re(); return; }
        const tmp = LB.resp[+i]; LB.resp[+i] = LB.resp[+s]; LB.resp[+s] = tmp; re();
      },
    });
    $("#labCheck").onclick = () => {
      LB.checked = true;
      const g = labGrade(p);
      labRecord(p.id, Math.round((100 * g.filter(Boolean).length) / p.steps.length));
      re();
    };
  }

  function labStepHtml(p) {
    const fin = LB.done.length === p.steps.length;
    const score = fin ? Math.round((100 * p.steps.length) / (p.steps.length + LB.miss)) : 0;
    return `<div class="card lab-steps">
      <ol class="lab-done">${LB.done.map((k) => `<li><div>${labTxt(p, k)}</div><div class="lab-why ok">✓ ${esc(labItem(p, k).why)}</div></li>`).join("")}
        ${fin ? "" : `<li class="lab-q"><b>Bước ${LB.done.length + 1} là gì?</b></li>`}</ol>
      ${fin ? `<div class="lab-score ${LB.miss ? "bad" : "ok"}"><b>Xong quy trình!</b> ${LB.miss ? `Chọn sai ${LB.miss} lần (điểm ${score}%).` : "Không sai lần nào."}</div>`
        : `<div class="lab-opts">${LB.opts.map((k) => `<button class="opt lab-opt${LB.bad.includes(k) ? " wrong" : ""}" data-o="${k}" ${LB.bad.includes(k) ? "disabled" : ""}>${labTxt(p, k)}</button>`).join("")}</div>`}
      ${LB.msg ? `<div class="lab-why ${LB.msg.ok ? "ok" : "bad"}">${LB.msg.html}</div>` : ""}
      <div class="small muted">Đã sai: ${LB.miss} lần</div></div>`;
  }
  function bindLabStep(p) {
    $$(".lab-opt").forEach((b) => (b.onclick = () => {
      const k = b.dataset.o, it = labItem(p, k);
      if (k[0] === "s" && labReady(p, +k.slice(1), LB.done)) {
        LB.done.push(k); LB.msg = null;
        if (LB.done.length === p.steps.length) labRecord(p.id, Math.round((100 * p.steps.length) / (p.steps.length + LB.miss)));
        else labNextOpts(p);
      } else {
        LB.miss++; LB.bad.push(k);
        const need = k[0] === "s" ? it.after.filter((a) => !LB.done.includes("s" + a)).map((a) => `"${esc(p.steps[a].vi)}"`) : [];
        LB.msg = { ok: false, html: k[0] === "w" ? `✗ "${esc(it.vi)}" không thuộc quy trình: ${esc(it.why)}` : `✗ "${esc(it.vi)}" có trong quy trình nhưng chưa tới lượt: phải làm sau ${need.join(", ")}.` };
      }
      viewLabDrill(p);
    }));
  }

  function labExplain(p) {
    const flex = p.steps.some((s, i) => (i ? s.after.join() !== String(i - 1) : s.after.length));
    return `<div class="card lab-key">
      <h3>Quy trình đúng</h3>
      ${flex ? `<p class="small muted">Một số bước không phụ thuộc nhau nên có thể đổi chỗ. Cột "Cần trước" cho biết bước nào bắt buộc phải xong trước.</p>` : ""}
      <ol>${p.steps.map((s, i) => `<li><b>${esc(s.t)}</b>${labVi() ? `<div class="tr">${esc(s.vi)}</div>` : ""}<div class="small">${esc(s.why)}</div>
        ${flex ? `<div class="small muted">Cần trước: ${s.after.length ? s.after.map((a) => "bước " + (a + 1)).join(", ") : "không, làm lúc nào cũng được"}</div>` : ""}</li>`).join("")}</ol>
      <h3>Bước gây nhiễu</h3>
      <ul>${p.wrong.map((w) => `<li><b>${esc(w.t)}</b>${labVi() ? `<div class="tr">${esc(w.vi)}</div>` : ""}<div class="small">${esc(w.why)}</div></li>`).join("")}</ul>
      ${p.tip ? `<p class="lab-tip">💡 ${esc(p.tip)}</p>` : ""}
      <div class="row"><span>Câu trong đề: ${p.qids.map((i) => `<span class="badge acc">Q${i}</span>`).join(" ")}</span>
        <button class="btn" data-labq>Làm ${p.qids.length} câu này ngay</button></div>
    </div>`;
  }

  /* ---------- lab: danh tính & join domain ---------- */
  const IDL = DATA.idlab || null;
  const ID_TABS = [["concepts", "1. Ba khái niệm"], ["sim", "2. Mô phỏng đăng nhập"], ["scen", "3. Tình huống trong đề"], ["ca", "4. Dựng Conditional Access"], ["drill", "5. Luyện kiểu đề"]];
  const idStat = () => (P.idlab = P.idlab || { scen: {}, ca: {} });
  let IDS = null; // scenario/CA drill state
  const qChips = (ids) => ids.map((i) => `<button class="badge acc idq" data-idq="${i}" title="Mở câu Q${i}">Q${i}</button>`).join(" ");
  const bindQChips = (root = app, label = "Lab danh tính") => $$("[data-idq]", root).forEach((b) => (b.onclick = () => studyFrom([+b.dataset.idq], 0, label)));

  function viewIdLab(arg) {
    if (!IDL) return go("");
    const tab = ID_TABS.some(([k]) => k === arg) ? arg : "concepts";
    const st = idStat();
    const DRL = IDL.drill || [];
    const nS = IDL.scen.filter((s) => st.scen[s.id]).length, nC = IDL.ca.filter((c) => st.ca[c.id]).length, nD = DRL.filter((d) => (st.drill || {})[d.id] === 100).length;
    const allQ = [...new Set([...IDL.scen.flatMap((s) => s.qids), ...IDL.ca.flatMap((c) => c.qids), ...DRL.flatMap((d) => d.qids)])].sort((a, b) => a - b);
    app.innerHTML = `
      <h1>Lab: Danh tính, join domain &amp; Conditional Access</h1>
      <p class="muted">Ba cái tên AD DS, Microsoft Entra ID và Entra Domain Services xuất hiện trong rất nhiều câu. Lab đi theo bốn bước: hiểu từng khái niệm, tự bật tắt cấu hình để xem ai đăng nhập được, luyện các tình huống lấy từ đề, tự dựng chính sách Conditional Access, và cuối cùng làm câu kiểu đề bằng tiếng Anh.</p>
      <div class="card row">
        <div><b>${nS}/${IDL.scen.length}</b> tình huống đúng · <b>${nC}/${IDL.ca.length}</b> chính sách CA đúng · <b>${nD}/${DRL.length}</b> câu kiểu đề đúng hết
          <div class="bar" style="margin-top:6px;width:220px"><span class="ok" style="width:${pct(nS + nC + nD, IDL.scen.length + IDL.ca.length + DRL.length)}%"></span></div></div>
        <span class="spacer"></span>
        <button class="btn" id="idAllQ">Luyện ${allQ.length} câu liên quan trong đề</button>
      </div>
      <div class="seg id-tabs" role="tablist">${ID_TABS.map(([k, v]) => `<button role="tab" class="${tab === k ? "on" : ""}" data-idt="${k}">${v}</button>`).join("")}</div>
      <div id="idBody"></div>`;
    $$("[data-idt]").forEach((b) => (b.onclick = () => go("idlab/" + b.dataset.idt)));
    $("#idAllQ").onclick = () => studyFrom(allQ, 0, "Danh tính & join domain");
    ({ concepts: idConcepts, sim: idSimView, scen: idScenView, ca: idCaView, drill: idDrillView })[tab]($("#idBody"));
  }

  function idConcepts(el) {
    const C = IDL.concepts;
    el.innerHTML = `
      <div class="id-flow card">
        <div class="label">Ba dịch vụ nối với nhau thế nào</div>
        <div class="id-flow-row">
          <div class="id-node adds">🏢 <b>AD DS</b><span class="small">on-prem, bạn tự vận hành DC</span></div>
          <div class="id-arrow"><span>Entra Connect / Cloud Sync</span><b>→</b><span class="small muted">đồng bộ user, group, password hash</span></div>
          <div class="id-node entra">☁️ <b>Microsoft Entra ID</b><span class="small">cloud, đăng nhập AVD, MFA, CA</span></div>
          <div class="id-arrow"><span>đồng bộ một chiều</span><b>→</b><span class="small muted">tự động khi bật Entra DS</span></div>
          <div class="id-node entrads">🧰 <b>Entra Domain Services</b><span class="small">managed domain, Microsoft vận hành DC</span></div>
        </div>
        <p class="small muted">Không có chiều ngược lại: user tạo trong Entra ID không đi xuống AD DS on-prem, và AD DS với Entra DS là <b>hai domain khác nhau</b>.</p>
      </div>
      <div class="kn-grid id-cards">${C.map((c) => `<div class="card id-card ${c.id}">
        <h3>${c.icon} ${esc(c.name)}</h3>
        <p><b>${esc(c.one)}</b></p>
        <p class="lab-tip">🔎 ${esc(c.analogy)}</p>
        <ul>${c.points.map((p) => `<li>${inl(p)}</li>`).join("")}</ul>
        <div class="label">Từ khóa nhận ra trong đề</div>
        <div class="id-keys">${c.keys.map((k) => `<code>${esc(k)}</code>`).join(" ")}</div>
      </div>`).join("")}</div>
      <h2 class="section-title">So sánh nhanh</h2>
      <div class="card table-wrap"><table class="id-table"><thead><tr><th></th>${C.map((c) => `<th>${c.icon} ${esc(c.short)}</th>`).join("")}</tr></thead>
        <tbody>${IDL.rows.map((r) => `<tr><th>${esc(r[0])}</th>${r.slice(1).map((v) => `<td>${esc(v)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>
      <h2 class="section-title">Ba chữ "hybrid" hay gây nhầm</h2>
      <div class="grid g3">${IDL.hybrids.map(([h, d]) => `<div class="card"><b>${esc(h)}</b><p class="small">${esc(d)}</p></div>`).join("")}</div>
      <h2 class="section-title">Cách đọc một câu hỏi danh tính</h2>
      <div class="card"><ol>
        <li><b>Session host join vào đâu?</b> Tìm cụm "joined to …": domain on-prem (AD DS), managed domain (Entra DS), hay Microsoft Entra joined.</li>
        <li><b>User đến từ đâu?</b> Synced/hybrid, cloud-only, hay guest. Kết hợp với bước 1 để biết ai đăng nhập được.</li>
        <li><b>Cái cần cấu hình thuộc lớp nào?</b> Thiết lập trong Windows → GPO của đúng domain host join, hoặc Intune. Đăng nhập (MFA, vị trí, chu kỳ) → Conditional Access. Storage FSLogix → xác thực đi theo kiểu join của host.</li>
      </ol>
      <p class="row"><a class="btn primary" href="#/idlab/sim">Sang bước 2: mô phỏng đăng nhập →</a> <a class="btn ghost" href="#/learn/identity">Đọc bài Danh tính</a></p></div>`;
  }

  /* sign-in simulator: rules for each step */
  const SIM_OPTS = {
    join: [["adds", "AD DS on-prem (domain join)"], ["hybrid", "Microsoft Entra hybrid joined"], ["entrads", "Entra Domain Services (managed domain)"], ["entra", "Microsoft Entra joined"]],
    user: [["synced", "Hybrid: tạo trong AD, đồng bộ lên Entra"], ["cloud", "Cloud-only (tạo trong Entra ID)"], ["cloudold", "Cloud-only có từ trước khi bật Entra DS, chưa đổi mật khẩu"], ["guest", "Guest B2B (tenant khác)"], ["adonly", "Chỉ có trong AD, chưa đồng bộ"]],
    client: [["winjoined", "Windows join/đăng ký cùng tenant"], ["winother", "Windows cá nhân, không join"], ["mac", "macOS / Linux / Android / web"]],
    rdp: [["none", "Không thêm gì"], ["target", "targetisaadjoined:i:1"], ["sso", "enablerdsaadauth:i:1 (bật SSO)"]],
    store: [["none", "Không dùng FSLogix"], ["files-adds", "Azure Files, AD DS authentication"], ["files-entrads", "Azure Files, identity source Entra DS"], ["files-kerb", "Azure Files, Microsoft Entra Kerberos"], ["anf", "Azure NetApp Files"]],
  };
  const simDefault = () => ({ join: "adds", user: "synced", client: "winjoined", rdp: "none", role: true, ag: true, store: "none" });
  function idSim(s) {
    const out = [];
    const step = (title, ok, text, q = []) => out.push({ title, ok, text, q }); // ok: true | false | "warn" | "info"
    const domainJoin = s.join === "adds" || s.join === "hybrid";
    const inEntra = s.user !== "adonly";
    const mgmt = { adds: ["GPO của domain on-prem. Chưa dùng được Intune/Endpoint Manager: muốn dùng thì cấu hình host thành Microsoft Entra hybrid joined.", [76, 135, 151, 208]], hybrid: ["GPO của domain on-prem và Intune (auto-enroll nhờ hybrid join).", [138, 139, 151, 208]],
      entrads: ["GPO AADDC Users / AADDC Computers (sửa từ máy đã join, bằng tài khoản AAD DC Administrators). GPO on-prem không áp.", [68, 69, 106, 147]], entra: ["Intune. Không có GPO.", [139]] }[s.join];
    step("Quản lý thiết lập Windows trên host", "info", mgmt[0], mgmt[1]);
    // 1. feed
    if (!inEntra) step("① Đăng nhập Entra ID để tải feed", false, "User chưa được đồng bộ nên Entra ID không biết user này. AVD luôn bắt đăng nhập Entra ID trước, nên dừng ở đây.", [113]);
    else if (!s.ag) step("① Đăng nhập Entra ID để tải feed", false, "Đăng nhập được Entra ID nhưng feed trống: user chưa được gán vào application group.", [129, 123]);
    else step("① Đăng nhập Entra ID để tải feed", true, s.user === "guest" ? "Guest đăng nhập bằng tài khoản tenant nhà và thấy app group đã gán." : "User có trong Entra ID và đã được gán application group.", [129]);
    if (out[out.length - 1].ok !== true) return out;
    // 2. connection / authentication path to the host
    if (s.join === "entra") {
      if (s.user === "guest" && s.rdp !== "sso") { step("② Xác thực tới session host", false, "Guest (external identity) chỉ kết nối được khi bật SSO bằng Microsoft Entra authentication (enablerdsaadauth:i:1).", [111]); return out; }
      if (s.client !== "winjoined" && s.rdp === "none") { step("② Xác thực tới session host", false, "Host Entra joined, nhưng thiết bị không join cùng tenant nên không xác thực được kiểu cũ. Thêm targetisaadjoined:i:1 (đăng nhập bằng username/password) hoặc bật SSO.", [289, 261, 300]); return out; }
      step("② Xác thực tới session host", true, s.rdp === "sso" ? "SSO bằng Microsoft Entra authentication (app Windows Cloud Login). Mọi loại client đều dùng được." : s.client === "winjoined" ? "Thiết bị Windows join/đăng ký cùng tenant nên xác thực trực tiếp được." : "targetisaadjoined:i:1 cho phép đăng nhập bằng username/password từ thiết bị không join.", s.rdp === "sso" ? [173, 84] : [261]);
    } else {
      step("② Xác thực tới session host", true, s.rdp === "none" ? "Host join domain: client gửi username/password, host hỏi DC bằng Kerberos/NTLM." : `Host join domain nên ${s.rdp === "target" ? "targetisaadjoined:i:1 không có tác dụng (chỉ dành cho host Entra joined)" : "SSO cần thêm Entra Kerberos cho host join domain, ngoài phạm vi đề"}. Đăng nhập bằng username/password như bình thường.`, []);
    }
    // 3. Windows sign-in
    const W = "③ Đăng nhập Windows trên host";
    if (domainJoin) {
      if (s.user === "synced") step(W, true, "User có tài khoản trong AD DS nên DC xác thực được.", [103]);
      else { step(W, false, `Host join AD DS chỉ nhận tài khoản có trong AD. ${s.user === "guest" ? "Guest" : "User cloud-only"} không có tài khoản AD.`, [103, 111]); return out; }
    } else if (s.join === "entrads") {
      if (s.user === "guest") { step(W, false, "Guest không có password hash trong tenant của bạn, nên không đăng nhập được managed domain. (Đề chỉ cho guest vào host Entra joined.)", [111]); return out; }
      if (s.user === "cloudold") { step(W, false, "User cloud-only có từ trước khi bật Entra DS chưa có password hash trong managed domain. Cho user đổi mật khẩu một lần là được.", [40]); return out; }
      step(W, true, s.user === "synced" ? "User hybrid được đồng bộ Entra ID → Entra DS (cần bật password hash sync trên Entra Connect)." : "User cloud-only đã có password hash nên managed domain xác thực được.", [40]);
    } else {
      if (!s.role) { step(W, false, "Báo lỗi \"your account is not configured to sign in\": thiếu role Virtual Machine User Login (hoặc Administrator Login) trên VM/resource group.", [268]); return out; }
      step(W, true, `Host Entra joined nhận ${({ synced: "user hybrid", cloud: "user cloud-only", cloudold: "user cloud-only", guest: "guest" })[s.user]} có role Virtual Machine User Login.`, [268, 111]);
    }
    // 4. FSLogix
    const F = "④ Mount profile FSLogix";
    const hostTxt = { adds: "AD DS", hybrid: "AD DS (hybrid joined)", entrads: "Entra DS", entra: "Entra joined" }[s.join];
    if (s.store === "none") step(F, "info", "Không dùng FSLogix: profile nằm cục bộ trên host, đổi host là mất profile.", []);
    else if (s.store === "files-adds") {
      if (domainJoin && s.user === "synced") step(F, true, "Storage join cùng domain AD DS với host. Gán role Storage File Data SMB Share Contributor + quyền NTFS.", [137, 164]);
      else step(F, false, `Storage xác thực bằng AD DS on-prem, nhưng host là ${hostTxt}. Xác thực storage phải khớp với nơi host join${s.join === "entrads" ? ": join storage vào managed domain Entra DS" : s.join === "entra" ? ": dùng Microsoft Entra Kerberos" : ""}.`, s.join === "entrads" ? [187] : [273]);
    } else if (s.store === "files-entrads") {
      if (s.join === "entrads") step(F, true, "Bật identity source Entra Domain Services trên storage account, khớp với managed domain của host.", [114, 187, 288]);
      else step(F, false, `Identity source Entra DS chỉ dành cho host join managed domain. Host này là ${hostTxt}.`, [114, 187]);
    } else if (s.store === "files-kerb") {
      if (s.join === "adds" || s.join === "entrads") step(F, false, `Entra Kerberos dành cho host Entra joined hoặc hybrid joined. Host ${hostTxt} thì dùng ${s.join === "adds" ? "AD DS authentication" : "identity source Entra DS"}.`, [273]);
      else if (s.user === "synced") step(F, true, "Host lấy Kerberos ticket từ Entra ID để mount SMB. User hybrid có SID AD nên gán NTFS được.", [273, 160, 113]);
      else step(F, "warn", "Theo đáp án đề: không được. Entra Kerberos cho Azure Files cần user hybrid (Q113, Q174). Tài liệu Microsoft mới hỗ trợ thêm cloud-only và guest, nhưng đi thi thì chọn hybrid.", [113, 90, 174]);
    } else if (s.store === "anf") {
      if (s.join === "entra") step(F, false, "Volume SMB của Azure NetApp Files phải join AD DS hoặc Entra DS qua Active Directory connection. Host Entra joined không có domain, dùng Azure Files + Entra Kerberos.", [170]);
      else step(F, true, `Tạo Active Directory connection tới ${s.join === "entrads" ? "managed domain Entra DS" : "domain AD DS"}, rồi tạo SMB volume.`, [22, 150]);
    }
    return out;
  }

  let SIM = null;
  function idSimView(el) {
    SIM = SIM || simDefault();
    const sel = (k, label) => `<label class="id-f"><span class="label">${label}</span><select data-sim="${k}">${SIM_OPTS[k].map(([v, t]) => `<option value="${v}" ${SIM[k] === v ? "selected" : ""}>${esc(t)}</option>`).join("")}</select></label>`;
    const res = idSim(SIM);
    const fail = res.find((r) => r.ok === false), warn = res.find((r) => r.ok === "warn");
    const icon = (ok) => ({ true: "✓", false: "✗", warn: "⚠", info: "ℹ" })[ok];
    el.innerHTML = `
      <p class="muted">Đổi từng lựa chọn và xem đăng nhập dừng ở đâu. Mỗi bước có lý do và số câu trong đề. Bấm các nút "Tình huống trong đề" để nạp nhanh một cấu hình.</p>
      <div class="card"><div class="label">Tình huống trong đề</div>
        <div class="row" style="flex-wrap:wrap;gap:6px">${IDL.presets.map((p, i) => `<button class="chip" data-pre="${i}">${esc(p.label)}</button>`).join("")}
          <button class="chip" data-pre="reset">↺ Mặc định</button></div></div>
      <div class="id-sim">
        <div class="card id-sim-in">
          ${sel("join", "Session host join vào")}
          ${sel("user", "Tài khoản người dùng")}
          ${sel("client", "Thiết bị của người dùng")}
          ${sel("rdp", "RDP property của host pool")}
          <label class="chip"><input type="checkbox" data-simc="ag" ${SIM.ag ? "checked" : ""}> Đã gán vào application group</label>
          <label class="chip"><input type="checkbox" data-simc="role" ${SIM.role ? "checked" : ""}> Có role Virtual Machine User Login <span class="small muted">(chỉ host Entra joined cần)</span></label>
          ${sel("store", "Lưu profile FSLogix trên")}
        </div>
        <div class="card id-sim-out">
          <div class="lab-score ${fail ? "bad" : warn ? "warn" : "ok"}"><b>${fail ? "✗ Không vào được" : warn ? "⚠ Vào được Windows, profile tùy đáp án" : "✓ Vào được desktop"}</b>${fail ? ` · dừng ở: ${esc(fail.title.replace(/^\S+ /, ""))}` : ""}</div>
          <ol class="id-steps">${res.map((r) => `<li class="${r.ok === true ? "ok" : r.ok === false ? "bad" : r.ok}"><span class="id-ic">${icon(r.ok)}</span><div><b>${esc(r.title)}</b><div class="small">${esc(r.text)}</div>${r.q.length ? `<div class="small">${qChips(r.q)}</div>` : ""}</div></li>`).join("")}</ol>
          ${fail ? `<p class="small muted">Các bước sau không chạy vì đã dừng ở bước trên.</p>` : ""}
        </div>
      </div>
      <p class="row"><a class="btn primary" href="#/idlab/scen">Sang bước 3: tình huống trong đề →</a></p>`;
    $$("[data-sim]", el).forEach((s) => (s.onchange = () => { SIM[s.dataset.sim] = s.value; idSimView(el); }));
    $$("[data-simc]", el).forEach((c) => (c.onchange = () => { SIM[c.dataset.simc] = c.checked; idSimView(el); }));
    $$("[data-pre]", el).forEach((b) => (b.onclick = () => { SIM = b.dataset.pre === "reset" ? simDefault() : Object.assign(simDefault(), IDL.presets[+b.dataset.pre].s); idSimView(el); }));
    bindQChips(el);
  }

  function idScenView(el) {
    const st = idStat();
    if (!IDS || IDS.kind !== "scen") IDS = { kind: "scen", order: {}, picked: {}, first: {} };
    const groups = [...new Set(IDL.scen.map((s) => s.group))];
    el.innerHTML = `
      <p class="muted">Mỗi tình huống rút gọn từ các câu trong đề. Chọn một đáp án để xem giải thích. Kết quả lần chọn đầu tiên được lưu vào tiến độ.</p>
      <div class="row"><button class="btn" id="idScenReset">Làm lại tất cả (xáo trộn)</button>
        <button class="btn ghost" id="idScenWrong">Chỉ hiện câu chưa đúng</button></div>
      ${groups.map((g) => `<h2 class="section-title">${esc(g)}</h2>${IDL.scen.filter((s) => s.group === g && (!IDS.onlyWrong || !st.scen[s.id])).map((s) => {
        const ord = (IDS.order[s.id] = IDS.order[s.id] || shuffle(s.opts.map((_, i) => i)));
        const pk = IDS.picked[s.id];
        return `<div class="card id-scen" data-sc="${s.id}">
          <p><b>${esc(s.q)}</b> ${st.scen[s.id] ? '<span class="badge ok">✓</span>' : ""}</p>
          <div class="lab-opts">${ord.map((i, n) => `<button class="opt${pk != null ? (i === 0 ? " right" : pk === i ? " wrong" : "") : ""}" data-o="${i}" ${pk != null ? "disabled" : ""}><span class="k">${"ABCD"[n]}</span><span>${esc(s.opts[i])}</span></button>`).join("")}</div>
          ${pk != null ? `<div class="lab-why ${pk === 0 ? "ok" : "bad"}">${pk === 0 ? "✓ Đúng." : "✗ Chưa đúng."} ${esc(s.why)}</div><div class="small">Câu trong đề: ${qChips(s.qids)}</div>` : ""}
        </div>`; }).join("")}`).join("")}
      <p class="row"><a class="btn primary" href="#/idlab/ca">Sang bước 4: dựng Conditional Access →</a></p>`;
    $$(".id-scen", el).forEach((card) => {
      const s = IDL.scen.find((x) => x.id === card.dataset.sc);
      $$(".opt", card).forEach((b) => (b.onclick = () => {
        const i = +b.dataset.o;
        IDS.picked[s.id] = i;
        if (!(s.id in IDS.first)) { IDS.first[s.id] = i === 0; if (i === 0) st.scen[s.id] = Date.now(); else delete st.scen[s.id]; saveP(); }
        const y = window.scrollY; idScenView(el); window.scrollTo(0, y);
      }));
    });
    $("#idScenReset").onclick = () => { IDS = null; idScenView(el); };
    $("#idScenWrong").onclick = () => { IDS.onlyWrong = !IDS.onlyWrong; idScenView(el); };
    bindQChips(el);
  }

  /* exam-style drill, shared by the labs. cfg: items, st (id -> best %), intro, badge(d), chip(d), label, after(d), onSave() */
  let DR = null;
  const drVi = () => prefs.idVi !== false;
  function drStart(items, id) {
    const d = items.find((x) => x.id === id) || items[0];
    DR = { id: d.id, checked: false, resp: d.kind === "order" ? d.steps.map(() => null) : d.kind === "mcq" ? [""] : d.rows.map(() => ""), pool: null, rowOrder: null };
    if (d.kind === "order") DR.pool = shuffle([...d.steps.map((_, i) => "s" + i), ...d.wrong.map((_, i) => "w" + i)]);
    if (d.kind === "mcq") DR.pool = shuffle(d.opts.map((_, i) => String(i)));
    if (d.kind === "select") DR.opts = d.rows.map((r) => shuffle(r.opts));
  }
  const drTxt = (d, k) => (k[0] === "s" ? d.steps[+k.slice(1)] : d.wrong[+k.slice(1)]);
  function drGrade(d) {
    if (d.kind === "order") return DR.resp.map((k, i) => !!k && k[0] === "s" && d.steps[+k.slice(1)].after.every((a) => DR.resp.slice(0, i).includes("s" + a)));
    if (d.kind === "mcq") return [DR.resp[0] === "0"];
    if (d.kind === "select") return d.rows.map((r, i) => r.ans.includes(DR.resp[i]));
    return d.rows.map((r, i) => r.ans === DR.resp[i]);
  }
  const drStem = (d) => d.stem.map((b) => (typeof b === "string" ? `<p>${esc(b)}</p>`
    : `<table class="id-table drill-tbl"><thead><tr>${b.table[0].map((h) => `<th>${esc(h)}</th>`).join("")}</tr></thead><tbody>${b.table.slice(1).map((r) => `<tr>${r.map((c) => `<td>${esc(c)}</td>`).join("")}</tr>`).join("")}</tbody></table>`)).join("");
  function idDrillView(el) {
    const st = idStat(); st.drill = st.drill || {};
    const JB = { adds: "AD DS", entrads: "Entra DS", entra: "Entra joined", mix: "nhiều kiểu" };
    drillView(el, {
      items: IDL.drill, st: st.drill, label: "Lab danh tính", badge: (d) => JB[d.join], chip: (d) => d.chip || JB[d.join],
      intro: "Câu hỏi viết bằng tiếng Anh như đề thật. Các câu trong cùng một nhóm dùng <b>chung một bộ lựa chọn</b>, chỉ khác kiểu join của session host. Làm hết một nhóm để thấy chi tiết nào trong đề làm đáp án đổi.",
      after: (d) => (d.fam.startsWith("FSLogix") ? `<div class="card"><div class="label">Bảng ghi nhớ</div><table class="id-table"><tr><th>Session host</th><th>Storage (Azure Files)</th></tr>
        <tr><td>Join AD DS on-prem</td><td>Join storage vào cùng domain (AD DS authentication)</td></tr>
        <tr><td>Join Entra Domain Services</td><td>Identity source Microsoft Entra Domain Services</td></tr>
        <tr><td>Microsoft Entra joined</td><td>Microsoft Entra Kerberos + bật Kerberos ticket retrieval trên host</td></tr></table></div>` : ""),
    });
  }
  function drillView(el, cfg) {
    const { items, st } = cfg;
    if (!DR || !items.some((x) => x.id === DR.id)) drStart(items, items.find((x) => !st[x.id])?.id || items[0].id);
    const d = items.find((x) => x.id === DR.id), idx = items.indexOf(d);
    const g = DR.checked ? drGrade(d) : null, nOk = g ? g.filter(Boolean).length : 0, all = g && nOk === g.length;
    const fams = [...new Set(items.map((x) => x.fam))];
    let area = "";
    if (d.kind === "order") {
      const used = new Set(DR.resp.filter(Boolean));
      area = `<div class="dd lab-dd${g ? " locked" : ""}">
        <div class="dd-pool"><div class="label">Actions</div>${DR.pool.map((k) => `<div class="dd-item${used.has(k) ? " used" : ""}${g && k[0] === "w" && !used.has(k) ? " trap" : ""}" ${g ? "" : 'tabindex="0"'} data-dk="${k}">${esc(drTxt(d, k).t)}</div>`).join("")}</div>
        <div class="dd-area"><div class="label">Answer area</div>${DR.resp.map((k, i) => {
          const why = !g ? "" : !k ? `<div class="lab-why bad">Bỏ trống.</div>` : k[0] === "w" ? `<div class="lab-why bad">✗ ${esc(drTxt(d, k).why)}</div>`
            : g[i] ? `<div class="lab-why ok">✓ ${esc(drTxt(d, k).why)}</div>` : `<div class="lab-why bad">✗ Có trong quy trình nhưng đặt quá sớm.</div>`;
          return `<div class="dd-row"><span class="dd-label">Step ${i + 1}</span><div class="dd-slot${k ? " filled" : ""}${g ? (g[i] ? " right" : " wrong") : ""}" data-ds="${i}">${k ? esc(drTxt(d, k).t) : '<span class="muted">Bấm một action để đặt vào đây</span>'}</div>${why}</div>`; }).join("")}
        </div></div>`;
    } else if (d.kind === "mcq") {
      area = `<div class="lab-opts">${DR.pool.map((k, n) => { const on = DR.resp[0] === k, [text, why] = d.opts[+k];
        return `<button class="opt${g ? (k === "0" ? " right" : on ? " wrong" : "") : on ? " sel" : ""}" data-dm="${k}" aria-pressed="${on}" ${g ? "disabled" : ""}><span class="k">${"ABCD"[n]}</span><span>${esc(text)}${g ? `<span class="small dm-why">${inl(why)}</span>` : ""}</span></button>`; }).join("")}</div>`;
    } else if (d.kind === "select") {
      area = `<div class="label">Answer area</div><div class="ix">${d.rows.map((r, i) => `<div class="ix-row${g ? (g[i] ? " right" : " wrong") : ""}"><div class="ix-label">${esc(r.label)}</div>
        <select data-dr="${i}" ${g ? "disabled" : ""}><option value="">— Chọn —</option>${DR.opts[i].map((o) => `<option ${DR.resp[i] === o ? "selected" : ""}>${esc(o)}</option>`).join("")}</select>
        ${g ? `<div class="lab-why ${g[i] ? "ok" : "bad"}">${g[i] ? "✓" : `✗ Đúng: ${esc(r.ans.join(" hoặc "))}.`} ${esc(r.why)}</div>` : ""}</div>`).join("")}</div>`;
    } else {
      area = `<div class="label">Answer area</div><div class="ix"><table class="yn"><tr><th>Statements</th><th>Yes</th><th>No</th></tr>
        ${d.rows.map((r, i) => `<tr class="${g ? (g[i] ? "right" : "wrong") : ""}"><td>${esc(r.t)}${g ? `<div class="lab-why ${g[i] ? "ok" : "bad"}">${g[i] ? "✓" : `✗ Đúng là ${r.ans}.`} ${esc(r.why)}</div>` : ""}</td>
          ${["Yes", "No"].map((v) => `<td class="c"><label class="yn-opt${g && r.ans === v ? " key" : ""}"><input type="radio" name="dyn${i}" value="${v}" data-dyn="${i}" ${DR.resp[i] === v ? "checked" : ""} ${g ? "disabled" : ""}><span class="sr">${v}</span></label></td>`).join("")}</tr>`).join("")}</table></div>`;
    }
    const ready = DR.resp.every(Boolean);
    const next = items[(idx + 1) % items.length];
    el.innerHTML = `
      <p class="muted">${cfg.intro}</p>
      <div class="card drill-nav">${fams.map((f) => `<div class="drill-fam"><span class="small"><b>${esc(f)}</b></span>
        ${items.filter((x) => x.fam === f).map((x) => `<button class="chip${x.id === d.id ? " on" : ""}" data-dg="${x.id}">${st[x.id] === 100 ? "✓ " : st[x.id] != null ? `${st[x.id]}% ` : ""}${esc(cfg.chip(x))}</button>`).join("")}</div>`).join("")}</div>
      <div class="card qcard drill-card">
        <div class="row small muted"><span>${idx + 1}/${items.length} · ${esc(d.fam)}${cfg.badge ? ` · <span class="badge">${esc(cfg.badge(d))}</span>` : ""}</span><span class="spacer"></span>
          <label class="chip"><input type="checkbox" id="drVi" ${drVi() ? "checked" : ""}> Gợi ý tiếng Việt</label></div>
        <div class="stem">${drStem(d)}</div>
        ${drVi() ? `<p class="tr">${esc(d.vi)}</p>` : ""}
        ${area}
        ${g ? `<div class="card lab-score ${all ? "ok" : "bad"}"><b>${all ? "Chính xác!" : d.kind === "mcq" ? "Chưa đúng." : `Đúng ${nOk}/${g.length}`}</b> ${esc(d.why)}${d.qids.length ? `<div class="small" style="margin-top:6px">Câu trong đề: ${qChips(d.qids)}</div>` : ""}</div>` : ""}
        <div class="row" style="margin-top:12px">
          ${g ? `<button class="btn" id="drAgain">Làm lại câu này</button>` : `<button class="btn primary" id="drCheck" ${ready ? "" : "disabled"}>Kiểm tra</button>${d.kind === "order" ? `<button class="btn ghost" id="drClear">Xóa answer area</button>` : ""}`}
          <span class="spacer"></span>
          <button class="btn ${g ? "primary" : ""}" id="drNext">Câu tiếp →</button>
        </div>
      </div>
      ${g && cfg.after ? cfg.after(d) : ""}`;
    const re = () => { const y = window.scrollY; drillView(el, cfg); window.scrollTo(0, y); };
    $$("[data-dg]", el).forEach((b) => (b.onclick = () => { drStart(items, b.dataset.dg); re(); }));
    $("#drVi").onchange = (e) => { prefs.idVi = e.target.checked; savePrefs(); re(); };
    $("#drNext").onclick = () => { drStart(items, next.id); re(); };
    if ($("#drAgain")) $("#drAgain").onclick = () => { drStart(items, d.id); re(); };
    if ($("#drClear")) $("#drClear").onclick = () => { DR.resp = DR.resp.map(() => null); re(); };
    if ($("#drCheck")) $("#drCheck").onclick = () => {
      DR.checked = true;
      const gg = drGrade(d), p = Math.round((100 * gg.filter(Boolean).length) / gg.length);
      st[d.id] = Math.max(st[d.id] || 0, p); saveP(); if (cfg.onSave) cfg.onSave(); re();
    };
    if (g) return bindQChips(el, cfg.label);
    $$("[data-dk]", el).forEach((it) => {
      it.onclick = () => { if (it.classList.contains("used")) return; const e = DR.resp.indexOf(null); if (e >= 0) { DR.resp[e] = it.dataset.dk; re(); } };
      it.onkeydown = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); it.click(); } };
    });
    $$("[data-ds]", el).forEach((s) => (s.onclick = () => { const i = +s.dataset.ds; if (DR.resp[i]) { DR.resp[i] = null; re(); } }));
    $$("[data-dm]", el).forEach((o) => (o.onclick = () => { DR.resp[0] = o.dataset.dm; re(); }));
    $$("[data-dr]", el).forEach((s) => (s.onchange = () => { DR.resp[+s.dataset.dr] = s.value; re(); }));
    $$("[data-dyn]", el).forEach((r) => (r.onchange = () => { DR.resp[+r.dataset.dyn] = r.value; re(); }));
  }

  function idCaView(el) {
    const st = idStat();
    if (!IDS || IDS.kind !== "ca") IDS = { kind: "ca", resp: {}, checked: {} };
    el.innerHTML = `
      <p class="muted">Một chính sách Conditional Access có ba phần: <b>áp cho ai và ứng dụng nào</b> (Users, Target resources), <b>khi nào</b> (Conditions), và <b>yêu cầu gì</b> (Grant để cho phép/chặn, Session để điều khiển phiên). Với mỗi yêu cầu, chọn giá trị cho từng ô rồi bấm Kiểm tra.</p>
      <div class="card id-ca-legend small">
        <b>Mẹo nhớ:</b> MFA, compliant device, authentication strength, Block → <b>Grant</b>. Xác thực lại sau N giờ → <b>Session: Sign-in frequency</b>. Văn phòng/quốc gia → <b>Conditions: Locations</b>. Trình duyệt → <b>Conditions: Client apps</b>. Tải feed → app <b>Azure Virtual Desktop</b>. Đăng nhập host có SSO → app <b>Windows Cloud Login</b>.
      </div>
      ${IDL.ca.map((c, n) => {
        const r = (IDS.resp[c.id] = IDS.resp[c.id] || {}), chk = IDS.checked[c.id];
        return `<div class="card id-ca" data-ca="${c.id}">
          <p><b>${n + 1}. ${esc(c.req)}</b> ${st.ca[c.id] ? '<span class="badge ok">✓</span>' : ""}</p>
          <div class="id-ca-grid">
            <div class="id-f"><span class="label">Users</span><div class="id-fixed">Nhóm người dùng AVD</div></div>
            ${IDL.caSlots.map((sl) => { const ok = chk && c.ans[sl.id].includes(r[sl.id]);
              return `<label class="id-f${chk ? (ok ? " id-ok" : " id-bad") : ""}"><span class="label">${esc(sl.label)}</span>
              <select data-slot="${sl.id}" ${chk ? "disabled" : ""}><option value="">— Chọn —</option>${sl.opts.map((o) => `<option ${r[sl.id] === o ? "selected" : ""}>${esc(o)}</option>`).join("")}</select>
              ${chk && !ok ? `<span class="small">Đúng: ${esc(c.ans[sl.id].join(" hoặc "))}</span>` : ""}</label>`; }).join("")}
          </div>
          ${chk ? `<div class="lab-why ${IDL.caSlots.every((sl) => c.ans[sl.id].includes(r[sl.id])) ? "ok" : "bad"}">${esc(c.why)}</div>
            <div class="row small">Câu trong đề: ${qChips(c.qids)} <span class="spacer"></span><button class="btn" data-caredo>Làm lại</button></div>`
            : `<button class="btn primary" data-cacheck ${IDL.caSlots.every((sl) => r[sl.id]) ? "" : "disabled"}>Kiểm tra</button>`}
        </div>`; }).join("")}
      <p class="row"><a class="btn primary" href="#/idlab/drill">Sang bước 5: luyện kiểu đề →</a></p>`;
    $$(".id-ca", el).forEach((card) => {
      const c = IDL.ca.find((x) => x.id === card.dataset.ca), r = IDS.resp[c.id];
      const re = () => { const y = window.scrollY; idCaView(el); window.scrollTo(0, y); };
      $$("select", card).forEach((s) => (s.onchange = () => { r[s.dataset.slot] = s.value; re(); }));
      const ck = $("[data-cacheck]", card);
      if (ck) ck.onclick = () => {
        IDS.checked[c.id] = true;
        if (IDL.caSlots.every((sl) => c.ans[sl.id].includes(r[sl.id]))) st.ca[c.id] = Date.now(); else delete st.ca[c.id];
        saveP(); re();
      };
      const rd = $("[data-caredo]", card);
      if (rd) rd.onclick = () => { IDS.checked[c.id] = false; IDS.resp[c.id] = {}; re(); };
    });
    bindQChips(el);
  }

  /* ---------- lab: RDP Properties, NSG, Policy hay Conditional Access ---------- */
  const CTL = DATA.ctllab || null;
  const CTL_TOOL = CTL ? Object.fromEntries(CTL.tools.map((t) => [t.id, t])) : {};
  const CTL_TABS = [["map", "1. Năm công cụ"], ["sim", "2. Mô phỏng kết nối"], ["sort", "3. Phân loại nhanh"], ["drill", "4. Luyện kiểu đề"]];
  const CTL_LABEL = "RDP, NSG, Policy hay CA";
  const ctlStat = () => { const s = (P.ctl = P.ctl || {}); s.sort = s.sort || {}; s.drill = s.drill || {}; s.miss = s.miss || {}; return s; };
  const ctlTag = (id) => `<span class="ctl-tag ${id}">${CTL_TOOL[id].icon} ${esc(CTL_TOOL[id].name)}</span>`;

  function viewCtlLab(arg) {
    if (!CTL) return go("");
    const tab = CTL_TABS.some(([k]) => k === arg) ? arg : "map";
    const st = ctlStat();
    const allQ = [...new Set([...CTL.sort.flatMap((x) => x.q), ...CTL.drill.flatMap((d) => d.qids)])].sort((a, b) => a - b);
    app.innerHTML = `
      <h1>Lab: RDP Properties, NSG, Policy hay Conditional Access?</h1>
      <p class="muted">Đề hay đưa cả bốn thứ này vào cùng một câu rồi hỏi "What should you use?". Lab giúp bạn nhận ra mỗi yêu cầu thuộc tầng nào: đăng nhập, kết nối, Windows trên host, mạng, hay tài nguyên Azure.</p>
      <div class="card row">
        <div id="ctlHead"></div>
        <span class="spacer"></span>
        <button class="btn" id="ctlAllQ">Luyện ${allQ.length} câu liên quan trong đề</button>
      </div>
      <div class="seg id-tabs" role="tablist">${CTL_TABS.map(([k, v]) => `<button role="tab" aria-selected="${tab === k}" class="${tab === k ? "on" : ""}" data-ctt="${k}">${v}</button>`).join("")}</div>
      <div id="ctlBody"></div>`;
    $$("[data-ctt]").forEach((b) => (b.onclick = () => go("ctllab/" + b.dataset.ctt)));
    $("#ctlAllQ").onclick = () => studyFrom(allQ, 0, CTL_LABEL);
    ctlHead();
    const body = $("#ctlBody");
    if (tab === "map") ctlMap(body);
    else if (tab === "sim") ctlSimView(body);
    else if (tab === "sort") ctlSortView(body);
    else drillView(body, {
      items: CTL.drill, st: st.drill, label: CTL_LABEL, chip: (d) => d.chip, onSave: ctlHead,
      intro: "Câu hỏi viết bằng tiếng Anh như đề thật. Trong mỗi nhóm, bối cảnh và lựa chọn gần giống nhau, chỉ yêu cầu đổi. Làm hết một nhóm để thấy cụm từ nào làm đáp án đổi.",
    });
  }

  function ctlHead() {
    const st = ctlStat(), nS = CTL.sort.filter((x) => st.sort[x.id]).length, nD = CTL.drill.filter((d) => st.drill[d.id] === 100).length;
    $("#ctlHead").innerHTML = `<b>${nS}/${CTL.sort.length}</b> yêu cầu phân loại đúng · <b>${nD}/${CTL.drill.length}</b> câu kiểu đề đúng hết
      <div class="bar" style="margin-top:6px;width:220px"><span class="ok" style="width:${pct(nS + nD, CTL.sort.length + CTL.drill.length)}%"></span></div>`;
  }

  function ctlMap(el) {
    const node = (id, title, sub) => `<div class="id-node ctl-b ${id}"><span class="small">${CTL_TOOL[id].icon} ${esc(CTL_TOOL[id].name)}</span><b>${title}</b><span class="small muted">${sub}</span></div>`;
    el.innerHTML = `
      <div class="card">
        <div class="label">Một kết nối AVD đi qua những đâu</div>
        <div class="ctl-path">
          ${node("ca", "① Đăng nhập", "ai, từ đâu, thiết bị nào")}<b class="ctl-ar">→</b>
          ${node("rdp", "② Kết nối RDP", "clipboard, ổ đĩa, hiển thị")}<b class="ctl-ar">→</b>
          ${node("gpo", "③ Windows trên host", "thời gian phiên, ứng dụng")}<b class="ctl-ar">→</b>
          ${node("net", "④ Mạng của host", "ra Internet, tới server khác")}
        </div>
        <p class="small muted">${ctlTag("azp")} đứng ngoài đường đi này: nó quản việc tạo và cấu hình tài nguyên Azure, không quản người dùng hay phiên.</p>
      </div>
      <div class="kn-grid id-cards ctl-cards">${CTL.tools.map((t) => `<div class="card id-card ctl-b ${t.id}">
        <h3>${t.icon} ${esc(t.name)}</h3>
        <p class="lab-tip"><b>${esc(t.ask)}</b></p>
        <p class="small"><b>Cấu hình ở:</b> ${esc(t.where)}<br><b>Có tác dụng:</b> ${esc(t.when)}</p>
        <ul>${t.can.map((c) => `<li>${inl(c)}</li>`).join("")}</ul>
        <p class="small ctl-no"><b>Không làm được:</b> ${inl(t.cannot)}</p>
        <div class="label">Từ khóa trong đề</div>
        <div class="id-keys">${t.keys.map((k) => `<code>${esc(k)}</code>`).join(" ")}</div>
      </div>`).join("")}</div>
      <h2 class="section-title">Sáu cặp dễ nhầm nhất</h2>
      <div class="ctl-pairs">${CTL.pairs.map(([a, ta, b, tb, how]) => `<div class="card">
        <div class="ctl-pair"><div><p>${esc(a)}</p>${ctlTag(ta)}</div><div><p>${esc(b)}</p>${ctlTag(tb)}</div></div>
        <p class="small">${inl(how)}</p></div>`).join("")}</div>
      <p class="row"><a class="btn primary" href="#/ctllab/sim">Sang bước 2: mô phỏng kết nối →</a> <a class="btn ghost" href="#/learn/security-ux">Đọc bài Bảo mật và trải nghiệm phiên</a></p>`;
  }

  /* connection simulator: which control stops which action */
  const CTL_SIM = {
    loc: ["Người dùng đang ở", null, [["office", "Văn phòng"], ["home", "Nhà"]]],
    ca: ["Conditional Access", "ca", [["none", "Không có chính sách"], ["mfa", "Grant: Require MFA"], ["loc", "Block mọi nơi trừ named location văn phòng"], ["freq", "Session: Sign-in frequency 8 giờ"]]],
    rdp: ["RDP Properties", "rdp", [["on", "redirectclipboard:i:1 (cho phép)"], ["off", "redirectclipboard:i:0 (tắt)"]]],
    pol: ["Policy trên host (GPO / Intune)", "gpo", [["none", "Không có chính sách"], ["idle", "Ngắt phiên rảnh sau 15 phút"], ["limit", "Giới hạn phiên 8 giờ"], ["oneway", "Chặn clipboard từ phiên ra máy"], ["screen", "Screen capture protection"]]],
    nsg: ["NSG trên subnet của host", "net", [["none", "Rule mặc định"], ["inhome", "Deny inbound từ IP nhà"], ["outnet", "Outbound: Allow service tag của AVD, Deny Internet"], ["outall", "Outbound: Deny Internet, không có Allow"]]],
  };
  const ctlDefault = () => ({ loc: "home", ca: "none", rdp: "on", pol: "none", nsg: "none" });
  function ctlSim(s) {
    const out = [];
    const add = (title, ok, by, text) => out.push({ title, ok, by, text }); // by = control that decided, or null
    if (s.ca === "loc" && s.loc === "home") {
      add("Đăng nhập AVD", false, "ca", "IP nhà không thuộc named location nên bị chặn ngay lúc đăng nhập.");
      return out;
    }
    add("Đăng nhập AVD", true, s.ca === "none" ? null : "ca", { none: "Không có chính sách nào, chỉ cần tài khoản và mật khẩu.", mfa: "Phải qua MFA rồi mới vào được.", loc: "Văn phòng nằm trong named location nên được vào.", freq: "Vào được. Sau 8 giờ, lần kết nối mới sẽ phải xác thực lại." }[s.ca]);
    if (s.nsg === "outall") {
      add("Mở phiên trên session host", false, "net", "Host phải gọi ra dịch vụ AVD. Deny hết outbound mà quên service tag thì host không còn sẵn sàng nhận phiên.");
      return out;
    }
    add("Mở phiên trên session host", true, null, s.nsg === "inhome" ? "Rule Deny inbound từ IP nhà không có tác dụng: client và host đều gọi ra gateway của Microsoft, không có gói tin nào đi thẳng từ nhà vào subnet." : "Client và host gặp nhau ở gateway của Microsoft, không cần mở cổng inbound.");
    const noClip = s.rdp === "off";
    add("Copy chữ từ phiên ra máy mình", !noClip && s.pol !== "oneway", noClip ? "rdp" : s.pol === "oneway" ? "gpo" : null, noClip ? "Clipboard redirection đã tắt ở host pool." : s.pol === "oneway" ? "Policy trên host chặn chiều server → client." : "Clipboard được chuyển hướng cả hai chiều.");
    add("Dán chữ từ máy mình vào phiên", !noClip, noClip ? "rdp" : null, noClip ? "RDP Properties tắt là tắt cả hai chiều." : s.pol === "oneway" ? "Policy chỉ chặn chiều đi ra, chiều đi vào vẫn dùng được." : "Clipboard được chuyển hướng cả hai chiều.");
    add("Mở một trang web trong phiên", s.nsg !== "outnet", s.nsg === "outnet" ? "net" : null, s.nsg === "outnet" ? "Trang web nằm ngoài các service tag được Allow nên rơi vào rule Deny Internet. Phiên AVD vẫn chạy." : "Host ra Internet theo rule outbound mặc định.");
    add("Chụp màn hình phiên trên máy mình", s.pol !== "screen", s.pol === "screen" ? "gpo" : null, s.pol === "screen" ? "Nội dung phiên bị che trong ảnh chụp." : "Không có gì ngăn, kể cả khi đã tắt clipboard.");
    add("Rời máy 30 phút, phiên vẫn còn", s.pol !== "idle", s.pol === "idle" ? "gpo" : null, s.pol === "idle" ? "Session Time Limits ngắt phiên rảnh sau 15 phút." : "Không có idle timeout nên phiên vẫn mở.");
    add("Làm việc liên tục 9 giờ", s.pol !== "limit", s.pol === "limit" ? "gpo" : null, s.pol === "limit" ? "Session Time Limits ngắt phiên ở giờ thứ 8." : s.ca === "freq" ? "Sign-in frequency 8 giờ không ngắt phiên đang mở, chỉ hỏi lại khi phải kết nối lại." : "Không có giới hạn thời lượng phiên.");
    return out;
  }
  let CSIM = null; // { s, pre }
  function ctlSimView(el) {
    CSIM = CSIM || { s: ctlDefault(), pre: null };
    const res = ctlSim(CSIM.s), p = CSIM.pre == null ? null : CTL.presets[CSIM.pre];
    const re = () => { const y = window.scrollY; ctlSimView(el); window.scrollTo(0, y); };
    el.innerHTML = `
      <p class="muted">Bật từng công cụ và xem hành động nào của người dùng bị chặn, do công cụ nào. Thử bật NSG chặn IP nhà để thấy vì sao nó không thay được Conditional Access.</p>
      <div class="card"><div class="label">Thử một giải pháp trong đề</div>
        <div class="row" style="flex-wrap:wrap;gap:6px">${CTL.presets.map((x, i) => `<button class="chip${CSIM.pre === i ? " on" : ""}" data-cp="${i}">${esc(x.label)}</button>`).join("")}
          <button class="chip" data-cp="reset">↺ Mặc định</button></div>
        ${p ? `<div class="lab-score ctl-note ${p.ok ? "ok" : "bad"}"><b>Yêu cầu: ${esc(p.goal)}</b><br>${p.ok ? "✓ Đạt." : "✗ Không đạt."} ${esc(p.note)}<div class="small">Câu trong đề: ${qChips(p.q)}</div></div>` : ""}</div>
      <div class="id-sim">
        <div class="card id-sim-in">${Object.entries(CTL_SIM).map(([k, [label, , opts]]) => `<label class="id-f"><span class="label">${esc(label)}</span>
          <select data-cs="${k}">${opts.map(([v, t]) => `<option value="${v}" ${CSIM.s[k] === v ? "selected" : ""}>${esc(t)}</option>`).join("")}</select></label>`).join("")}</div>
        <div class="card id-sim-out"><div class="label">Người dùng làm được gì</div>
          <ol class="id-steps" style="margin-top:0">${res.map((r) => `<li class="${r.ok ? "ok" : "bad"}"><span class="id-ic">${r.ok ? "✓" : "✗"}</span><div><b>${esc(r.title)}</b>${r.ok ? "" : ` · bị chặn`} ${r.by ? ctlTag(r.by) : ""}<div class="small">${esc(r.text)}</div></div></li>`).join("")}</ol>
          ${res.length < 3 ? `<p class="small muted">Chưa vào được phiên nên các hành động sau không xảy ra.</p>` : ""}</div>
      </div>
      <p class="row"><a class="btn primary" href="#/ctllab/sort">Sang bước 3: phân loại nhanh →</a></p>`;
    $$("[data-cs]", el).forEach((x) => (x.onchange = () => { CSIM.s[x.dataset.cs] = x.value; CSIM.pre = null; re(); }));
    $$("[data-cp]", el).forEach((b) => (b.onclick = () => {
      const i = b.dataset.cp;
      CSIM = i === "reset" ? { s: ctlDefault(), pre: null } : { s: Object.assign(ctlDefault(), CTL.presets[+i].s), pre: +i };
      re();
    }));
    bindQChips(el, CTL_LABEL);
  }

  /* one requirement at a time, five buttons */
  let CSORT = null; // { ids, i, pick, log: [[id, picked]] }
  function ctlSortStart(ids) { CSORT = { ids: shuffle([...ids]), i: 0, pick: null, log: [] }; }
  function ctlSortView(el) {
    const st = ctlStat(), all = CTL.sort.map((x) => x.id), todo = all.filter((id) => !st.sort[id]);
    if (!CSORT) ctlSortStart(todo.length ? todo : all);
    const re = () => { const y = window.scrollY; ctlSortView(el); window.scrollTo(0, y); };
    const by = (id) => CTL.sort.find((x) => x.id === id);
    if (CSORT.i >= CSORT.ids.length) {
      const bad = CSORT.log.filter(([id, p]) => by(id).tool !== p);
      const pairs = Object.entries(st.miss).filter(([, n]) => n > 0).sort((a, b) => b[1] - a[1]).slice(0, 3);
      el.innerHTML = `
        <div class="card lab-score ${bad.length ? "bad" : "ok"}"><b>Đúng ${CSORT.log.length - bad.length}/${CSORT.log.length} yêu cầu</b></div>
        ${pairs.length ? `<div class="card"><div class="label">Bạn hay nhầm nhất (tính cả các lượt trước)</div>${pairs.map(([k, n]) => { const [r, w] = k.split(">"); return `<p>Đáp án là ${ctlTag(r)} nhưng chọn ${ctlTag(w)} · ${n} lần</p>`; }).join("")}</div>` : ""}
        ${bad.map(([id, p]) => { const x = by(id); return `<div class="card"><p><b>${ctlMark(x)}</b></p><p class="small">Bạn chọn ${ctlTag(p)} Đúng là ${ctlTag(x.tool)}</p><p class="small">${inl(x.why)}</p></div>`; }).join("")}
        <div class="row">${bad.length ? `<button class="btn primary" id="csBad">Làm lại ${bad.length} yêu cầu sai</button>` : ""}
          <button class="btn" id="csAll">Làm lại cả ${all.length} yêu cầu</button><span class="spacer"></span>
          <a class="btn ${bad.length ? "" : "primary"}" href="#/ctllab/drill">Sang bước 4: luyện kiểu đề →</a></div>`;
      if ($("#csBad")) $("#csBad").onclick = () => { ctlSortStart(bad.map(([id]) => id)); re(); };
      $("#csAll").onclick = () => { ctlSortStart(all); re(); };
      return;
    }
    const x = by(CSORT.ids[CSORT.i]), pk = CSORT.pick, ok = pk === x.tool;
    el.innerHTML = `
      <p class="muted">Đọc yêu cầu tiếng Anh và chọn công cụ. Sau khi chọn, cụm từ quyết định được tô vàng.</p>
      <div class="card ctl-sort">
        <div class="row small muted"><span>${CSORT.i + 1}/${CSORT.ids.length}</span><span class="spacer"></span>
          <label class="chip"><input type="checkbox" id="csVi" ${drVi() ? "checked" : ""}> Gợi ý tiếng Việt</label></div>
        <p class="ctl-req">${pk ? ctlMark(x) : esc(x.en)}</p>
        ${drVi() || pk ? `<p class="tr">${esc(x.vi)}</p>` : ""}
        <div class="ctl-btns">${CTL.tools.map((t) => `<button class="opt${pk ? (t.id === x.tool ? " right" : t.id === pk ? " wrong" : "") : ""}" data-ct="${t.id}" ${pk ? "disabled" : ""}><span>${t.icon}</span><span>${esc(t.name)}</span></button>`).join("")}</div>
        ${pk ? `<div class="lab-why ${ok ? "ok" : "bad"}">${ok ? "✓ Đúng." : `✗ Đúng là ${esc(CTL_TOOL[x.tool].name)}.`} ${inl(x.why)}</div>
          <div class="row small">${x.q.length ? `Câu trong đề: ${qChips(x.q)}` : `<span class="muted">Yêu cầu tự soạn, không có trong đề.</span>`}<span class="spacer"></span>
          <button class="btn primary" id="csNext">${CSORT.i + 1 < CSORT.ids.length ? "Tiếp →" : "Xem kết quả →"}</button></div>` : ""}
      </div>`;
    $("#csVi").onchange = (e) => { prefs.idVi = e.target.checked; savePrefs(); re(); };
    if (pk) { $("#csNext").onclick = () => { CSORT.i++; CSORT.pick = null; re(); }; $("#csNext").focus({ preventScroll: true }); return bindQChips(el, CTL_LABEL); }
    $$("[data-ct]", el).forEach((b) => (b.onclick = () => {
      const p = (CSORT.pick = b.dataset.ct);
      CSORT.log.push([x.id, p]);
      if (p === x.tool) st.sort[x.id] = Date.now();
      else { delete st.sort[x.id]; const k = x.tool + ">" + p; st.miss[k] = (st.miss[k] || 0) + 1; }
      saveP(); ctlHead(); re();
    }));
  }
  const ctlMark = (x) => { const i = x.en.indexOf(x.kw); return `${esc(x.en.slice(0, i))}<mark class="kw">${esc(x.kw)}</mark>${esc(x.en.slice(i + x.kw.length))}`; };

  /* ---------- knowledge widgets ---------- */
  const WIDGETS = {
    vmcalc(el) {
      el.innerHTML = `
        <div class="w-head"><strong>Tính cỡ host pool</strong><button class="btn ghost w-preset" data-preset="q55">Nạp ví dụ Q55</button></div>
        <div class="w-form">
          <label>Người dùng đồng thời<input type="number" data-k="u" min="1" max="20000" value="400"></label>
          <label>Workload<select data-k="w"><option value="6">Light: 6 người/vCPU</option><option value="4" selected>Medium: 4 người/vCPU</option><option value="2">Heavy: 2 người/vCPU</option><option value="1">Power: 1 người/vCPU (GPU)</option></select></label>
          <label>vCPU mỗi host<select data-k="c"><option>4</option><option selected>8</option><option>16</option></select></label>
          <label>Giá mỗi vCPU mỗi giờ (USD, tự nhập)<input type="number" data-k="p" min="0" step="0.005" value="0.05"></label>
          <label>Giờ chạy mỗi ngày khi có scaling plan <span class="muted" data-k="hv"></span><input type="range" data-k="h" min="2" max="24" value="10"></label>
          <label class="w-chk"><input type="checkbox" data-k="n"> Thêm 1 host dự phòng (N+1)</label>
        </div>
        <div class="w-out" data-k="out"></div>`;
      const g = (k) => el.querySelector(`[data-k="${k}"]`);
      const fmt = (n) => n.toLocaleString("vi-VN", { maximumFractionDigits: 0 });
      const calc = () => {
        const users = Math.max(1, Math.min(20000, +g("u").value || 1)), dens = +g("w").value, vcpu = +g("c").value, price = Math.max(0, +g("p").value || 0), hours = +g("h").value, spare = g("n").checked;
        g("hv").textContent = `(${hours} giờ)`;
        const per = vcpu * dens, need = Math.ceil(users / per), hosts = need + (spare ? 1 : 0);
        const series = dens === 1 ? `NV-series (GPU), ${vcpu} vCPU` : `D${vcpu}s_v5 (${vcpu} vCPU, ${vcpu * 4} GB RAM)`;
        const full = hosts * vcpu * price * 24 * 30, sched = hosts * vcpu * price * hours * 30;
        const shown = Math.min(hosts, 60), avg = users / need;
        const tiles = Array.from({ length: shown }, (_, i) => {
          const isSpare = spare && i === hosts - 1;
          const n = isSpare ? 0 : Math.min(per, Math.round(avg));
          return `<span class="w-host${isSpare ? " spare" : ""}" title="${isSpare ? "Host dự phòng" : `≈ ${n}/${per} phiên`}"><i style="height:${isSpare ? 0 : Math.round((n / per) * 100)}%"></i></span>`;
        }).join("") + (hosts > shown ? `<span class="small muted">+${hosts - shown} host</span>` : "");
        const warn = vcpu === 4 && dens === 1 ? '<p class="w-note bad-t">Power user với 4 vCPU chỉ chứa 4 người mỗi host. Nên chọn VM lớn hơn có GPU.</p>' : "";
        g("out").innerHTML = `
          <div class="w-kpis">
            <div><span>Người mỗi host</span><b>${per}</b><small>${vcpu} vCPU × ${dens}</small></div>
            <div><span>Số host</span><b>${hosts}</b><small>⌈${fmt(users)} ÷ ${per}⌉${spare ? " + 1" : ""}</small></div>
            <div><span>Max session limit</span><b>${per}</b><small>${spare ? `mất 1 host vẫn đủ ${fmt(need * per)} chỗ` : "đặt trên host pool"}</small></div>
            <div><span>Quota vCPU cần</span><b>${fmt(hosts * vcpu)}</b><small>theo family, theo region</small></div>
          </div>
          <div class="w-hosts" aria-label="Mỗi ô là một session host, phần tô màu là số phiên">${tiles}</div>
          <p class="w-note">Gợi ý cỡ VM: <b>${series}</b>. Cùng tổng vCPU thì chi phí gần như nhau, nên chọn cỡ host theo mật độ hợp lý (4–16 vCPU) và theo khả năng chịu lỗi.</p>
          <div class="w-cost">
            <div><span>Chạy 24/7</span><b>$${fmt(full)}</b><small>/ tháng</small></div>
            <div class="ok"><span>Scaling plan, ${hours} giờ/ngày</span><b>$${fmt(sched)}</b><small>tiết kiệm ${full ? Math.round((1 - sched / full) * 100) : 0}%</small></div>
          </div>
          <p class="w-note muted">Chỉ tính compute với giá bạn nhập (giá thật xem Azure Pricing Calculator theo region). Chưa gồm đĩa, storage profile, mạng. Reserved Instance hợp với số host chạy cả ngày, còn scaling plan hợp với phần chạy theo giờ.</p>${warn}`;
      };
      el.oninput = calc;
      el.querySelector(".w-preset").onclick = () => { g("u").value = 400; g("w").value = "4"; g("c").value = "4"; g("n").checked = false; calc(); };
      calc();
    },
    lbsim(el) {
      const st = { algo: "breadth", max: 4, n: 4, hosts: [], log: "Bấm “Thêm người dùng” để bắt đầu.", users: 0 };
      const reset = () => { st.hosts = Array.from({ length: st.n }, () => ({ s: 0, drain: false })); st.users = 0; st.log = "Bấm “Thêm người dùng” để bắt đầu."; };
      reset();
      const pick = () => {
        const ok = st.hosts.map((h, i) => ({ ...h, i })).filter((h) => !h.drain && h.s < st.max);
        if (!ok.length) return -1;
        ok.sort((a, b) => (st.algo === "breadth" ? a.s - b.s : b.s - a.s) || a.i - b.i);
        return ok[0].i;
      };
      const add = () => {
        const i = pick();
        if (i < 0) {
          const cap = st.hosts.filter((h) => !h.drain).length * st.max;
          st.log = `<span class="bad-t">Không còn host nhận phiên.</span> Sức chứa hiện tại ${cap} phiên (host drain không tính). Thực tế: scaling plan hoặc Start VM on Connect sẽ bật thêm host.`;
          return;
        }
        const before = st.hosts[i].s;
        st.hosts[i].s++; st.users++;
        st.log = st.algo === "breadth"
          ? `Người dùng ${st.users} → <b>Host ${i + 1}</b>: breadth-first chọn host <b>ít phiên nhất</b> (đang có ${before}).`
          : `Người dùng ${st.users} → <b>Host ${i + 1}</b>: depth-first chọn host <b>nhiều phiên nhất chưa đạt max ${st.max}</b> (đang có ${before}).`;
      };
      const render = () => {
        el.innerHTML = `
          <div class="w-head"><strong>Mô phỏng load balancing</strong>
            <span class="seg">${[["breadth", "Breadth-first"], ["depth", "Depth-first"]].map(([k, v]) => `<button class="btn${st.algo === k ? " on" : ""}" data-algo="${k}">${v}</button>`).join("")}</span></div>
          <div class="row small">
            <label>Max session limit <select data-k="max">${[2, 3, 4, 5, 6, 8].map((v) => `<option ${v === st.max ? "selected" : ""}>${v}</option>`).join("")}</select></label>
            <label>Số host <select data-k="n">${[2, 3, 4, 5, 6].map((v) => `<option ${v === st.n ? "selected" : ""}>${v}</option>`).join("")}</select></label>
            <span class="spacer"></span>
            <button class="btn primary" data-act="add">+ Thêm người dùng</button>
            <button class="btn" data-act="fill">+5</button>
            <button class="btn ghost" data-act="reset">Đặt lại</button>
          </div>
          <div class="lb-hosts">${st.hosts.map((h, i) => `<button class="lb-host${h.drain ? " drain" : ""}" data-h="${i}" title="Bấm để bật/tắt drain mode">
            <span class="lb-name">Host ${i + 1}</span>
            <span class="lb-slots">${Array.from({ length: st.max }, (_, k) => `<i class="${k < h.s ? "on" : ""}"></i>`).join("")}</span>
            <span class="small ${h.drain ? "bad-t" : "muted"}">${h.drain ? "Drain on" : `${h.s}/${st.max} phiên`}</span></button>`).join("")}</div>
          <p class="w-note" aria-live="polite">${st.log}</p>`;
      };
      el.onclick = (e) => {
        const b = e.target.closest("button"); if (!b) return;
        if (b.dataset.algo) st.algo = b.dataset.algo;
        else if (b.dataset.act === "add") add();
        else if (b.dataset.act === "fill") for (let k = 0; k < 5; k++) add();
        else if (b.dataset.act === "reset") reset();
        else if (b.dataset.h) { const h = st.hosts[+b.dataset.h]; h.drain = !h.drain; st.log = `Host ${+b.dataset.h + 1}: drain mode <b>${h.drain ? "On" : "Off"}</b>. ${h.drain ? "Phiên cũ vẫn chạy, nhưng host không nhận phiên mới." : "Host nhận phiên mới trở lại."}`; }
        render();
      };
      el.onchange = (e) => { const k = e.target.dataset.k; if (k) { st[k] = +e.target.value; if (k === "n") reset(); else st.hosts.forEach((h) => (h.s = Math.min(h.s, st.max))); render(); } };
      render();
    },
  };
  /* ---------- labs (phase 1) ---------- */
  Object.assign(WIDGETS, {
    // Scaling plan: hour-by-hour simulation of one pooled schedule.
    scaleplan(el) {
      const DEMAND = [.02, .02, .02, .02, .02, .03, .08, .3, .65, .9, 1, .95, .8, .9, 1, .95, .85, .6, .35, .15, .08, .05, .03, .02];
      const st = { total: 20, max: 10, peak: 100, ru: 7, pk: 9, rd: 17, op: 19, ruMin: 20, ruThr: 60, rdMin: 10, rdThr: 90, force: false, sel: 8 };
      const phaseOf = (h) => (h >= st.op || h < st.ru ? "op" : h >= st.rd ? "rd" : h >= st.pk ? "pk" : "ru");
      const PH = { ru: ["Ramp-up", "ac"], pk: ["Peak", "ok"], rd: ["Ramp-down", "warn"], op: ["Off-peak", "mut"] };
      const sim = () => {
        const M = st.max, out = [];
        let prev = 0;
        for (let k = 0; k < 48; k++) {
          const h = k % 24, ph = phaseOf(h), s = Math.round(st.peak * DEMAND[h]);
          const up = ph === "ru" || ph === "pk";
          const thr = (up ? st.ruThr : st.rdThr) / 100, minPct = up ? st.ruMin : st.rdMin;
          const min = Math.ceil((st.total * minPct) / 100), need = Math.ceil(s / (M * thr)), seats = Math.ceil(s / M);
          let run, why;
          const target = Math.max(min, need);
          if (ph === "ru") { run = Math.max(prev, target); why = prev > target ? "Ramp-up không tắt host, nên giữ số host đang chạy." : ""; }
          else if (ph === "pk") { run = Math.max(target, seats); why = ""; }
          else if (target >= prev) { run = target; why = ""; }
          else if (st.force) { run = Math.max(target, seats); why = "Force logoff bật: chọn host ít phiên nhất, bật drain mode, báo người dùng rồi đăng xuất sau thời gian chờ, sau đó tắt host."; }
          else { run = Math.max(target, Math.min(prev, s)); why = run > target ? "Không bật force logoff: host còn người dùng thì chưa tắt được, phải chờ họ tự đăng xuất (mô phỏng giả định người còn lại rải đều trên các host). Thử bật force logoff để so sánh." : ""; }
          run = Math.min(st.total, run);
          if (k >= 24) out.push({ h, ph, s, thr, min, need, run, why, minPct, used: run ? s / (run * M) : 0 });
          prev = run;
        }
        return out;
      };
      const render = () => {
        const d = sim(), M = st.max, cap = st.total * M;
        const hh = d.reduce((a, x) => a + x.run, 0), full = st.total * 24;
        const W = 720, H = 220, L = 34, B = 26, cw = (W - L - 6) / 24, sy = (H - B - 22) / st.total;
        const bars = d.map((x, i) => {
          const y = H - B - x.run * sy, sx = L + i * cw;
          return `<rect class="sp-bar ${x.h === st.sel ? "on" : ""}" x="${sx + 2}" y="${y}" width="${cw - 4}" height="${x.run * sy}" data-h="${x.h}"><title>${x.h}:00 · ${x.run} host chạy · ${x.s} phiên</title></rect>`;
        }).join("");
        const pts = d.map((x, i) => `${L + i * cw + cw / 2},${H - B - Math.min(st.total, x.s / M) * sy}`).join(" ");
        const bands = d.map((x, i) => `<rect class="sp-ph ${PH[x.ph][1]}" x="${L + i * cw}" y="2" width="${cw}" height="12"/>`).join("");
        const ticks = [0, 3, 6, 9, 12, 15, 18, 21].map((h) => `<text class="d-tm" x="${L + h * cw + cw / 2}" y="${H - 8}" text-anchor="middle" font-size="11">${h}h</text>`).join("");
        const yt = [0, Math.round(st.total / 2), st.total].map((v) => `<text class="d-tm" x="${L - 6}" y="${H - B - v * sy + 4}" text-anchor="end" font-size="11">${v}</text><line class="d-ln" x1="${L}" x2="${W - 6}" y1="${H - B - v * sy}" y2="${H - B - v * sy}" stroke-dasharray="2 4" opacity=".5"/>`).join("");
        const x = d.find((v) => v.h === st.sel);
        const over = d.some((v) => v.s > cap);
        el.innerHTML = `
          <div class="w-head"><strong>Lab: Scaling plan trong một ngày</strong><span class="row"><button class="btn ghost" data-pre="q54">Ví dụ Q54</button><button class="btn ghost" data-pre="def">Đặt lại</button></span></div>
          <div class="w-form">
            <label>Tổng số host trong pool <span class="muted" data-v="total"></span><input type="range" data-k="total" min="4" max="40" value="${st.total}"></label>
            <label>Max session limit mỗi host<input type="number" data-k="max" min="2" max="50" value="${st.max}"></label>
            <label>Số phiên lúc đông nhất <span class="muted" data-v="peak"></span><input type="range" data-k="peak" min="10" max="${cap}" value="${Math.min(st.peak, cap)}"></label>
            <label class="w-chk"><input type="checkbox" data-k="force" ${st.force ? "checked" : ""}> Ramp-down: force logoff người dùng</label>
          </div>
          <div class="sp-phases">
            ${[["ru", "Ramp-up"], ["pk", "Peak"], ["rd", "Ramp-down"], ["op", "Off-peak"]].map(([k, n]) => `<div class="sp-phase ${PH[k][1]}"><b>${n}</b><label>Bắt đầu <select data-k="${k}">${Array.from({ length: 24 }, (_, h) => `<option value="${h}" ${st[k] === h ? "selected" : ""}>${h}:00</option>`).join("")}</select></label>
              ${k === "ru" ? `<label>Minimum % host <span class="muted" data-v="ruMin"></span><input type="range" data-k="ruMin" min="0" max="100" step="5" value="${st.ruMin}"></label><label>Capacity threshold <span class="muted" data-v="ruThr"></span><input type="range" data-k="ruThr" min="10" max="100" step="5" value="${st.ruThr}"></label>` : ""}
              ${k === "rd" ? `<label>Minimum % host <span class="muted" data-v="rdMin"></span><input type="range" data-k="rdMin" min="0" max="100" step="5" value="${st.rdMin}"></label><label>Capacity threshold <span class="muted" data-v="rdThr"></span><input type="range" data-k="rdThr" min="10" max="100" step="5" value="${st.rdThr}"></label>` : ""}
              ${k === "pk" ? `<span class="small muted">Dùng ngưỡng và % tối thiểu của ramp-up.</span>` : ""}${k === "op" ? `<span class="small muted">Dùng ngưỡng và % tối thiểu của ramp-down.</span>` : ""}</div>`).join("")}
          </div>
          <div class="fig-scroll sp-chart"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Số host chạy theo giờ">${bands}${yt}${bars}<polyline class="sp-line" points="${pts}" fill="none"/>${ticks}</svg></div>
          <p class="small muted">Cột: số host đang chạy. Đường: số host tối thiểu để chứa hết phiên (phiên ÷ max session limit). Dải màu trên cùng là giai đoạn. Bấm một cột để xem cách tính.</p>
          ${x ? `<div class="w-note sp-explain"><b>${x.h}:00 · ${PH[x.ph][0]} · ${x.s} phiên</b><br>
            Tối thiểu: ${x.minPct}% × ${st.total} host = <b>${x.min}</b> host.
            Theo ngưỡng ${Math.round(x.thr * 100)}%: ⌈${x.s} ÷ (${M} × ${Math.round(x.thr * 100)}%)⌉ = <b>${x.need}</b> host.
            ⇒ Chạy <b>${x.run}</b> host, sức chứa đang dùng ${Math.round(x.used * 100)}%${x.run >= st.total && x.need > st.total ? ' <span class="bad-t">(đã bật hết host, ngưỡng vẫn bị vượt)</span>' : ""}.${x.why ? `<br>${x.why}` : ""}</div>` : ""}
          <div class="w-cost">
            <div><span>Chạy 24/7</span><b>${full}</b><small>giờ-host mỗi ngày</small></div>
            <div class="ok"><span>Với scaling plan</span><b>${hh}</b><small>tiết kiệm ${pct(full - hh, full)}% compute</small></div>
          </div>
          ${over ? '<p class="w-note bad-t">Số phiên vượt tổng sức chứa của pool. Cần thêm host hoặc tăng max session limit.</p>' : ""}
          <p class="w-note muted">Mô phỏng theo giờ và đơn giản hóa: autoscale thật kiểm tra vài phút một lần, chỉ tắt host không còn phiên, và đếm cả phiên disconnected. Công thức số host cần: phiên ÷ (max session limit × capacity threshold). Scaling plan phải cùng region và cùng loại pool với host pool.</p>`;
        $$("[data-v]", el).forEach((v) => (v.textContent = `(${st[v.dataset.v]}${/Min|Thr/.test(v.dataset.v) ? "%" : ""})`));
      };
      el.oninput = (e) => {
        const k = e.target.dataset.k; if (!k) return;
        st[k] = e.target.type === "checkbox" ? e.target.checked : +e.target.value;
        if (k === "max" || k === "total") st.peak = Math.min(st.peak, st.total * st.max);
        render();
      };
      el.onclick = (e) => {
        const b = e.target.closest("[data-h]");
        if (b) { st.sel = +b.dataset.h; return render(); }
        const p = e.target.closest("[data-pre]");
        if (!p) return;
        if (p.dataset.pre === "q54") Object.assign(st, { total: 20, max: 10, peak: 100, ru: 7, ruMin: 20, sel: 7 });
        else Object.assign(st, { total: 20, max: 10, peak: 100, ru: 7, pk: 9, rd: 17, op: 19, ruMin: 20, ruThr: 60, rdMin: 10, rdThr: 90, force: false, sel: 8 });
        render();
      };
      render();
    },

    // FSLogix: build the storage + registry config, then validate (editable).
    fslogix(el) {
      const st = { join: "adds", store: "std", mode: "pc", os: "w11", acct: "storage1", acct2: "storage2", share: "profiles", reg: null, prevent: true };
      const JOIN = { adds: "AD DS (domain on-prem/DC trên Azure)", aadds: "Microsoft Entra Domain Services", entra: "Microsoft Entra joined" };
      const STORE = { std: "Azure Files Standard (StorageV2)", prem: "Azure Files Premium (FileStorage)", anf: "Azure NetApp Files", blob: "Blob storage (BlockBlobStorage)" };
      const host = (a) => (st.store === "anf" ? `${a}-anf.contoso.com` : st.store === "blob" ? `${a}.blob.core.windows.net` : `${a}.file.core.windows.net`);
      const fresh = () => ({
        Enabled: "1",
        VHDLocations: st.mode === "pc" ? `\\\\${host(st.acct)}\\${st.share}` : "",
        CCDLocations: st.mode === "cc" ? `type=smb,connectionString=\\\\${host(st.acct)}\\${st.share};type=smb,connectionString=\\\\${host(st.acct2)}\\${st.share}` : "",
        PreventLoginWithFailure: st.prevent ? "1" : "0",
      });
      const BROKEN = {
        b1: ["Đường dẫn dạng URL", { VHDLocations: "https://storage1.file.core.windows.net/profiles" }],
        b2: ["Dùng cả hai giá trị", { VHDLocations: "\\\\storage1.file.core.windows.net\\profiles", CCDLocations: "type=smb,connectionString=\\\\storage2.file.core.windows.net\\profiles" }],
        b3: ["Trỏ vào Blob", { VHDLocations: "\\\\storage1.blob.core.windows.net\\profiles" }],
        b4: ["Cloud Cache sai cú pháp", { VHDLocations: "", CCDLocations: "\\\\storage1.file.core.windows.net\\profiles;\\\\storage2.file.core.windows.net\\profiles" }],
        b5: ["Quên bật", { Enabled: "0" }],
      };
      const checkSetup = () => {
        const r = [];
        const bad = (t) => r.push(["bad", t]), ok = (t) => r.push(["ok", t]), warn = (t) => r.push(["warn", t]);
        if (st.store === "blob") bad("FSLogix cần <b>SMB share</b>. Blob storage và tài khoản BlockBlobStorage/StorageV2 Premium không có file share (Q228, Q296).");
        else ok(`${STORE[st.store]} có SMB share, dùng được cho profile container.`);
        if (st.join === "entra" && st.os === "s2019") bad("Microsoft Entra Kerberos cho Azure Files không hỗ trợ Windows Server 2019 (Q283).");
        if (st.join === "entra" && st.store === "anf") warn("Azure NetApp Files cần Active Directory connection (AD DS hoặc Entra DS). Đề thường ghép ANF với host join domain.");
        if (st.store === "prem") warn("Premium file share chỉ có LRS và ZRS, không có GRS (Q63). Muốn giữ profile khi mất region thì dùng Cloud Cache.");
        if (st.mode === "cc") ok("Cloud Cache ghi đồng thời lên hai vị trí: đáp án cho yêu cầu \"replicate đồng bộ giữa hai region\" (Q227).");
        if (st.mode === "cc" && st.acct === st.acct2) bad("Cloud Cache cần hai vị trí khác nhau, nên đặt ở hai region.");
        return r;
      };
      const steps = () => {
        const s = [];
        if (st.store === "anf") s.push("Đăng ký resource provider <b>Microsoft.NetApp</b>, tạo NetApp account, capacity pool, <b>Active Directory connection</b>, rồi tạo <b>SMB volume</b> trên subnet đã delegate.");
        else if (st.store !== "blob") {
          s.push(st.join === "adds" ? "Join storage account vào AD DS bằng module <b>AzFilesHybrid</b>: <code>Join-AzStorageAccount</code> (Q137, Q164)."
            : st.join === "aadds" ? "Storage account → Identity-based access → chọn <b>Microsoft Entra Domain Services</b> (Q114, Q187)."
            : "Storage account → Identity-based access → chọn <b>Microsoft Entra Kerberos</b> (Q160, Q273). Trên session host bật <code>CloudKerberosTicketRetrievalEnabled = 1</code>.");
          s.push("Share-level (Azure RBAC): gán <b>Storage File Data SMB Share Contributor</b> cho nhóm người dùng AVD. Owner trên storage account không đủ (Q49).");
        }
        s.push("NTFS (Q315): nhóm người dùng <b>Modify, This folder only</b>; <b>CREATOR OWNER Modify, Subfolders and files only</b>; admin Full control. Lần đầu mount bằng storage account key để sửa ACL (Q284).");
        s.push("Cài FSLogix trong image, rồi đặt registry bên dưới (GPO dùng <code>fslogix.admx</code>, hoặc Intune).");
        return s;
      };
      const validate = (R) => {
        const errs = [], oks = [];
        const uncPath = (p) => {
          if (/^https?:/i.test(p)) return "là URL. FSLogix cần đường dẫn UNC dạng <code>\\\\máy\\share</code> (Q27).";
          if (/blob\.core/i.test(p)) return "trỏ vào Blob. Blob không có SMB share (Q153).";
          if (!/^\\\\[^\\]+\\[^\\]+/.test(p)) return "không phải đường dẫn UNC <code>\\\\máy\\share</code>.";
          return "";
        };
        if (R.Enabled !== "1") errs.push("<code>Enabled</code> phải là 1 thì Profile Container mới chạy.");
        const vhd = R.VHDLocations.trim(), ccd = R.CCDLocations.trim();
        if (vhd && ccd) errs.push("Có cả <code>VHDLocations</code> và <code>CCDLocations</code>. Chỉ dùng một trong hai: CCDLocations cho Cloud Cache, VHDLocations cho profile thường (Q144, Q161).");
        if (!vhd && !ccd) errs.push("Chưa có vị trí lưu profile: cần <code>VHDLocations</code> hoặc <code>CCDLocations</code>.");
        if (vhd) vhd.split(";").filter(Boolean).forEach((p) => { const m = uncPath(p.trim()); m ? errs.push(`VHDLocations <code>${esc(p)}</code> ${m}`) : oks.push(`VHDLocations <code>${esc(p)}</code> hợp lệ.`); });
        if (ccd) {
          const parts = ccd.split(";").filter(Boolean);
          parts.forEach((p) => {
            const m = p.trim().match(/^type=smb,connectionString=(.+)$/i);
            if (!m) return errs.push(`CCDLocations <code>${esc(p)}</code> thiếu cú pháp <code>type=smb,connectionString=\\\\…</code>.`);
            const e2 = uncPath(m[1]); e2 ? errs.push(`CCDLocations <code>${esc(m[1])}</code> ${e2}`) : oks.push(`Cloud Cache provider <code>${esc(m[1])}</code> hợp lệ.`);
          });
          if (parts.length < 2) errs.push("Cloud Cache chỉ có một provider thì không có dự phòng. Nên có ít nhất hai vị trí.");
        }
        if (R.PreventLoginWithFailure === "1") oks.push("<code>PreventLoginWithFailure = 1</code>: không gắn được profile thì chặn đăng nhập, không tạo profile tạm (Q178).");
        if (st.mode === "cc" && vhd && !ccd) errs.push("Bạn chọn Cloud Cache nhưng registry đang dùng VHDLocations.");
        return { errs, oks };
      };
      const ps = (R) => [`$k = "HKLM:\\SOFTWARE\\FSLogix\\Profiles"`, "New-Item -Path $k -Force | Out-Null",
        `New-ItemProperty -Path $k -Name Enabled -Value ${R.Enabled || 0} -PropertyType DWord -Force`,
        R.VHDLocations.trim() && `New-ItemProperty -Path $k -Name VHDLocations -Value "${R.VHDLocations.trim()}" -PropertyType MultiString -Force`,
        R.CCDLocations.trim() && `New-ItemProperty -Path $k -Name CCDLocations -Value "${R.CCDLocations.trim()}" -PropertyType MultiString -Force`,
        `New-ItemProperty -Path $k -Name PreventLoginWithFailure -Value ${R.PreventLoginWithFailure || 0} -PropertyType DWord -Force`].filter(Boolean).join("\n");
      const renderOut = () => {
        const v = validate(st.reg);
        $("[data-out]", el).innerHTML = `
          <div class="fx-verdict ${v.errs.length ? "bad" : "ok"}">${v.errs.length ? `✗ ${v.errs.length} lỗi cấu hình` : "✓ Registry hợp lệ"}</div>
          <ul class="fx-list">${v.errs.map((t) => `<li class="bad">${t}</li>`).join("")}${v.oks.map((t) => `<li class="ok">${t}</li>`).join("")}</ul>
          <details><summary class="small">Lệnh PowerShell tương ứng</summary><pre><code>${esc(ps(st.reg))}</code></pre></details>`;
      };
      const render = () => {
        if (!st.reg) st.reg = fresh();
        el.innerHTML = `
          <div class="w-head"><strong>Lab: Cấu hình FSLogix từ đầu đến cuối</strong></div>
          <div class="w-form">
            <label>Session host join kiểu<select data-k="join">${Object.entries(JOIN).map(([k, v]) => `<option value="${k}" ${st.join === k ? "selected" : ""}>${v}</option>`).join("")}</select></label>
            <label>Nơi lưu profile<select data-k="store">${Object.entries(STORE).map(([k, v]) => `<option value="${k}" ${st.store === k ? "selected" : ""}>${v}</option>`).join("")}</select></label>
            <label>OS session host<select data-k="os">${[["w11", "Windows 11 Enterprise multi-session"], ["s2022", "Windows Server 2022"], ["s2019", "Windows Server 2019"]].map(([k, v]) => `<option value="${k}" ${st.os === k ? "selected" : ""}>${v}</option>`).join("")}</select></label>
            <label>Chế độ<select data-k="mode"><option value="pc" ${st.mode === "pc" ? "selected" : ""}>Profile Container (1 vị trí)</option><option value="cc" ${st.mode === "cc" ? "selected" : ""}>Cloud Cache (2 region)</option></select></label>
            <label>Tên storage account<input type="text" data-k="acct" value="${esc(st.acct)}"></label>
            ${st.mode === "cc" ? `<label>Storage account thứ hai<input type="text" data-k="acct2" value="${esc(st.acct2)}"></label>` : ""}
            <label>Tên share<input type="text" data-k="share" value="${esc(st.share)}"></label>
          </div>
          <div class="label">1. Kiểm tra lựa chọn</div>
          <ul class="fx-list">${checkSetup().map(([c, t]) => `<li class="${c}">${t}</li>`).join("")}</ul>
          <div class="label">2. Các bước cần làm</div>
          <ol class="fx-steps">${steps().map((t) => `<li>${t}</li>`).join("")}</ol>
          <div class="label">3. Registry <code>HKLM\\SOFTWARE\\FSLogix\\Profiles</code>: sửa thử, lab kiểm tra ngay</div>
          <div class="row small fx-pre"><button class="btn" data-fx="fresh">Sinh cấu hình đúng</button><span class="muted">Tìm lỗi:</span>${Object.entries(BROKEN).map(([k, [n]]) => `<button class="btn ghost" data-fx="${k}">${n}</button>`).join("")}</div>
          <div class="fx-reg">${["Enabled", "VHDLocations", "CCDLocations", "PreventLoginWithFailure"].map((k) => `<label><code>${k}</code><input type="text" data-r="${k}" value="${esc(st.reg[k])}" spellcheck="false"></label>`).join("")}</div>
          <div data-out></div>`;
        renderOut();
      };
      el.oninput = (e) => {
        const r = e.target.dataset.r;
        if (r) { st.reg[r] = e.target.value; return renderOut(); }
        const k = e.target.dataset.k; if (!k) return;
        st[k] = e.target.value.trim();
        st.reg = fresh();
        if (e.target.tagName === "SELECT") render();
        else { $$("[data-r]", el).forEach((i) => (i.value = st.reg[i.dataset.r])); renderOut(); $$(".fx-list", el)[0].innerHTML = checkSetup().map(([c, t]) => `<li class="${c}">${t}</li>`).join(""); }
      };
      el.onclick = (e) => {
        const b = e.target.closest("[data-fx]"); if (!b) return;
        st.reg = fresh();
        if (b.dataset.fx !== "fresh") { st.mode = "pc"; st.store = st.store === "blob" ? "std" : st.store; st.reg = Object.assign(fresh(), BROKEN[b.dataset.fx][1]); }
        render();
        if (b.dataset.fx !== "fresh") $(".fx-reg", el).scrollIntoView({ block: "nearest" });
      };
      render();
    },

    // RBAC: put the least-privilege role(s) on each scenario.
    rbac(el) {
      const ROLES = ["Desktop Virtualization Contributor", "Desktop Virtualization Reader", "Host Pool Contributor", "Session Host Operator", "Application Group Contributor", "Workspace Contributor", "User Session Operator", "Desktop Virtualization User", "Desktop Virtualization Power On Contributor", "Desktop Virtualization Power On Off Contributor", "Virtual Machine User Login", "Virtual Machine Contributor", "User Access Administrator", "Storage File Data SMB Share Contributor"];
      const SC = [
        ["Helpdesk cần gửi tin nhắn, ngắt kết nối và đăng xuất phiên của người dùng, không được làm gì khác.", [6], "User Session Operator chỉ thao tác trên phiên người dùng (Q51)."],
        ["Nhân viên kế toán cần mở desktop AVD hằng ngày.", [7], "Desktop Virtualization User, gán trên <b>application group</b>. Đây là quyền của người dùng cuối (Q73)."],
        ["Admin quản lý app group và tự gán người dùng vào app group.", [4, 12], "Application Group Contributor quản lý app group nhưng không gán quyền được. Gán người dùng cần thêm User Access Administrator (Q58)."],
        ["Admin sửa RDP Properties của host pool, không cần tạo VM.", [2], "RDP Properties là thuộc tính của host pool, nên Host Pool Contributor là đủ (Q331)."],
        ["Admin thêm session host mới qua portal: tạo VM và đăng ký vào pool.", [2, 11], "Host Pool Contributor tạo token và sửa pool, còn tạo VM cần Virtual Machine Contributor (Q324)."],
        ["Service principal Azure Virtual Desktop cần bật VM cho Start VM on Connect.", [8], "Chỉ cần bật VM: Power On Contributor (Q79). Managed identity của VM không dùng được vì VM đang tắt."],
        ["Service principal Azure Virtual Desktop cần bật và tắt host cho scaling plan.", [9], "Scaling plan vừa bật vừa tắt host: Power On Off Contributor."],
        ["Người dùng mở desktop trên session host Microsoft Entra joined.", [7, 10], "Cần Desktop Virtualization User trên app group để thấy và mở desktop, và Virtual Machine User Login trên VM để đăng nhập Windows (Q268)."],
        ["Kiểm toán viên chỉ xem toàn bộ tài nguyên AVD.", [1], "Desktop Virtualization Reader: xem mọi thứ, không sửa."],
        ["Người dùng cần đọc và ghi profile FSLogix trên Azure Files.", [13], "Quyền dữ liệu SMB ở share-level: Storage File Data SMB Share Contributor. Owner/Contributor là quyền control plane, không mở được dữ liệu (Q49)."],
        ["Admin bật drain mode và xóa session host, không được sửa cấu hình host pool.", [3], "Session Host Operator thao tác trên session host, không ghi được host pool (Q74)."],
        ["Admin tạo workspace và đăng ký app group vào workspace, không quản lý host pool.", [5], "Workspace Contributor quản lý workspace (Q335)."],
      ];
      const st = { set: [], ans: {}, pick: null, checked: false };
      const newRound = () => { st.set = shuffle(SC.map((_, i) => i)).slice(0, 6); st.ans = {}; st.pick = null; st.checked = false; };
      newRound();
      const render = () => {
        const score = st.checked ? st.set.filter((i) => { const a = (st.ans[i] || []).slice().sort().join(); return a === SC[i][1].slice().sort().join(); }).length : 0;
        el.innerHTML = `
          <div class="w-head"><strong>Lab: Chọn role ít quyền nhất</strong><span class="row"><button class="btn ghost" data-act="new">Bộ tình huống khác</button></span></div>
          <p class="small muted">Kéo role vào tình huống, hoặc bấm một role rồi bấm vào tình huống. Có tình huống cần hai role. Bấm vào role trong ô để bỏ ra.</p>
          <div class="rb-roles">${ROLES.map((r, i) => `<button class="rb-role ${st.pick === i ? "on" : ""}" data-role="${i}">${r}</button>`).join("")}</div>
          <div class="rb-scen">${st.set.map((i) => {
            const a = st.ans[i] || [], ok = st.checked && a.slice().sort().join() === SC[i][1].slice().sort().join();
            return `<div class="rb-card ${st.checked ? (ok ? "ok" : "bad") : ""}" data-sc="${i}">
              <p>${SC[i][0]}</p>
              <div class="rb-drop">${a.map((r) => `<button class="rb-role in" data-rm="${r}">${ROLES[r]} ✕</button>`).join("") || '<span class="small muted">Thả role vào đây</span>'}</div>
              ${st.checked ? `<div class="small rb-exp">${ok ? "✓" : `✗ Đáp án: <b>${SC[i][1].map((r) => ROLES[r]).join(" + ")}</b>.`} ${SC[i][2]}</div>` : ""}</div>`;
          }).join("")}</div>
          <div class="row">${st.checked ? `<b class="${score === st.set.length ? "ok-t" : ""}">Đúng ${score}/${st.set.length} tình huống</b><span class="spacer"></span><button class="btn" data-act="retry">Sửa lại</button><button class="btn primary" data-act="new">Bộ khác</button>`
            : `<span class="spacer"></span><button class="btn primary" data-act="check" ${Object.keys(st.ans).length ? "" : "disabled"}>Kiểm tra</button>`}</div>`;
      };
      const put = (sc, r) => {
        if (st.checked) st.checked = false;
        const a = st.ans[sc] || (st.ans[sc] = []);
        if (!a.includes(r) && a.length < 3) a.push(r);
        render();
      };
      el.onclick = (e) => {
        const rm = e.target.closest("[data-rm]");
        if (rm) { const sc = +rm.closest("[data-sc]").dataset.sc; st.ans[sc] = st.ans[sc].filter((x) => x !== +rm.dataset.rm); if (!st.ans[sc].length) delete st.ans[sc]; st.checked = false; return render(); }
        const role = e.target.closest("[data-role]");
        if (role) { st.pick = st.pick === +role.dataset.role ? null : +role.dataset.role; return render(); }
        const card = e.target.closest("[data-sc]");
        if (card && st.pick !== null) { put(+card.dataset.sc, st.pick); return; }
        const act = e.target.closest("[data-act]")?.dataset.act;
        if (act === "check") { st.checked = true; render(); }
        else if (act === "retry") { st.checked = false; render(); }
        else if (act === "new") { newRound(); render(); }
      };
      ptrDrag(el, { items: "[data-role]", targets: "[data-sc]", drop: (r, c) => put(+c.dataset.sc, +r.dataset.role) });
      render();
    },

    // License decision tree with exam-style scenarios.
    license(el) {
      const Q = {
        who: ["Ai sẽ dùng AVD?", [["in", "Nhân viên nội bộ của tổ chức"], ["ext", "Người dùng bên ngoài (khách hàng, đối tác)"]]],
        os: ["Session host chạy OS gì?", [["client", "Windows 10/11 Enterprise hoặc multi-session"], ["server", "Windows Server"]]],
        lic: ["Người dùng đang có license nào?", [["m365", "Microsoft 365 E3/E5/A3/A5/F3/Business Premium"], ["win", "Windows Enterprise E3/E5, Windows VDA, Education A3/A5"], ["o365", "Chỉ có Office 365 E1/E3"], ["none", "Chưa có license nào"]]],
      };
      const RES = {
        "in.client.m365": ["Không cần mua thêm license", "License hiện có đã gồm quyền dùng Windows client cho AVD."],
        "in.client.win": ["Không cần mua thêm license", "Windows Enterprise E3/E5 hoặc VDA đã có quyền truy cập AVD."],
        "in.client.o365": ["Mua thêm Windows Enterprise E3", "Office 365 E1/E3 không có quyền Windows (Q17). Windows Enterprise E3 là lựa chọn rẻ nhất có đủ quyền, rẻ hơn mua Microsoft 365 E5."],
        "in.client.none": ["Mua Microsoft 365 E3/E5/F3/Business Premium hoặc Windows Enterprise E3/E5", "Chọn gói rẻ nhất có quyền Windows client."],
        "in.server": ["RDS CAL kèm Software Assurance", "Hoặc RDS User Subscription License. Quyền Windows client không dùng được cho Windows Server (Q11, Q287). Nếu có license kèm SA thì dùng Azure Hybrid Benefit với <code>LicenseType = Windows_Server</code>."],
        "ext.client": ["Per-user access pricing", "Bật ở cấp <b>subscription</b>, không bật theo host pool hay app group (Q264). Tính tiền theo người dùng ngoài thực sự kết nối trong tháng. Người dùng nội bộ dùng chung subscription vẫn dùng license sẵn có (Q171)."],
        "ext.server": ["RDS CAL", "Per-user access pricing chỉ áp dụng cho session host Windows client. Windows Server vẫn cần RDS CAL (Q166)."],
      };
      const SCN = [
        ["500 nhân viên có Office 365 E1, session host Windows 10 multi-session. Chọn license rẻ nhất.", "in.client.o365"],
        ["Ứng dụng của phòng kế toán chỉ chạy trên Windows Server, publish dạng RemoteApp.", "in.server"],
        ["Đối tác bên ngoài dùng một RemoteApp trên Windows 11 multi-session.", "ext.client"],
        ["Nhân viên có Microsoft 365 E5, cần desktop Windows 11 multi-session.", "in.client.m365"],
      ];
      const st = { path: [], scn: null };
      const nextQ = () => {
        const [w, o] = st.path;
        if (!w) return "who"; if (!o) return "os";
        if (w === "in" && o === "client" && st.path.length < 3) return "lic";
        return null;
      };
      const label = (k, v) => Q[k][1].find((x) => x[0] === v)[1];
      const render = () => {
        const q = nextQ(), key = st.path.join(".");
        const res = !q && RES[key];
        const sc = st.scn !== null ? SCN[st.scn] : null;
        el.innerHTML = `
          <div class="w-head"><strong>Lab: Chọn license cho AVD</strong><button class="btn ghost" data-act="reset">Làm lại</button></div>
          <div class="row small lc-scn"><span class="muted">Thử với tình huống đề:</span>${SCN.map((s, i) => `<button class="btn ${st.scn === i ? "on" : "ghost"}" data-scn="${i}">Tình huống ${i + 1}</button>`).join("")}</div>
          ${sc ? `<div class="tip">${sc[0]}</div>` : ""}
          <div class="lc-path">${st.path.map((v, i) => `<span class="chip">${esc(label(["who", "os", "lic"][i], v))}</span>`).join('<span class="muted">→</span>')}</div>
          ${q ? `<div class="lc-q"><b>${Q[q][0]}</b><div class="lc-opts">${Q[q][1].map(([v, t]) => `<button class="btn" data-v="${v}">${t}</button>`).join("")}</div></div>` : ""}
          ${res ? `<div class="lc-res"><div class="label">Kết quả</div><h3>${res[0]}</h3><p>${res[1]}</p>
            <p class="small">Luôn trả thêm <b>hạ tầng Azure</b>: compute, storage, networking (Q252). ${st.path[1] === "client" ? "Session host Windows client cần <code>LicenseType = Windows_Client</code>, nếu không Azure tính thêm phí Windows vào giá VM (Q61, Q275)." : ""}</p>
            ${sc ? (sc[1] === key ? '<p class="ok-t"><b>✓ Khớp đáp án của tình huống.</b></p>' : `<p class="bad-t"><b>✗ Chưa khớp.</b> Đọc lại tình huống và thử lại.</p>`) : ""}</div>` : ""}`;
      };
      el.onclick = (e) => {
        const v = e.target.closest("[data-v]");
        if (v) { st.path.push(v.dataset.v); return render(); }
        const s = e.target.closest("[data-scn]");
        if (s) { st.scn = +s.dataset.scn; st.path = []; return render(); }
        if (e.target.closest("[data-act=reset]")) { st.path = []; st.scn = null; render(); }
      };
      render();
    },
  });
  const mountWidgets = (root) => $$(".kn-widget", root).forEach((el) => WIDGETS[el.dataset.widget]?.(el));

  /* ---------- knowledge ---------- */
  function topicStat(t) {
    const seen = t.qids.filter((id) => stat(id));
    return { seen: seen.length, ok: seen.filter((id) => stat(id).last === "c").length, wrong: seen.filter((id) => stat(id).last === "w").length };
  }
  function viewLearn(id) {
    const t = KN_BY.get(id);
    if (!t) {
      app.innerHTML = `
        <h1>Kiến thức theo chủ đề</h1>
        <p class="muted">Ghi chú ngắn bằng tiếng Việt: bảng so sánh, ví dụ tính toán và mẹo thi. Mỗi chủ đề đi theo vòng <b>Đọc → Thử tay ở lab → Kiểm tra nhanh → Luyện tập từ đề → Làm câu đề</b>, kèm thẻ nhớ để ôn lại theo lịch.</p>
        ${CARDS.length ? `<div class="card row"><div><b>Thẻ nhớ:</b> ${cardStats(CARDS).due} thẻ đến hạn, ${cardStats(CARDS).fresh} thẻ chưa học</div><span class="spacer"></span><a class="btn primary" href="#/cards">Ôn thẻ nhớ</a></div>` : ""}
        <div class="kn-grid">${KN.map((t, i) => { const s = topicStat(t); return `<a class="card kn-card" href="#/learn/${t.id}">
          <span class="kn-no">${String(i + 1).padStart(2, "0")}</span><strong>${esc(t.title)}</strong>
          <span class="small muted">${t.toc.length} mục · ${t.qids.length} câu liên quan</span>
          <span class="kn-bar"><i style="width:${pct(s.ok, t.qids.length)}%"></i></span>
          <span class="small muted">Đã làm ${s.seen}/${t.qids.length}${s.wrong ? ` · ${s.wrong} sai` : ""}${t.nquiz ? ` · luyện tập ${quizStat(t).ok}/${t.nquiz}` : ""}</span></a>`; }).join("")}</div>`;
      return;
    }
    const i = KN.indexOf(t), s = topicStat(t);
    const prev = KN[i - 1], next = KN[i + 1];
    const wrongIn = t.qids.filter((q) => stat(q)?.last === "w");
    const qrow = (q) => { const st = stat(q.id); return `<li><a href="#" data-q="${q.id}">Q${q.id}</a> <span class="small">${esc(firstLine(q))}</span> ${!st ? "" : st.last === "c" ? '<span class="pill ok">Đúng</span>' : '<span class="pill bad">Sai</span>'}</li>`; };
    app.innerHTML = `
      <p class="crumb small"><a href="#/learn">Kiến thức</a> › Chủ đề ${i + 1}/${KN.length}</p>
      <h1>${esc(t.title)}</h1>
      <div class="kn-layout">
        <article class="card kn-body">${t.html}</article>
        <aside class="kn-side">
          <div class="card">
            <div class="label">Mục lục</div>
            <ol class="kn-toc">${t.toc.map((h) => `<li><a href="#" data-sec="${h.id}">${esc(h.t.replace(/^\d+\.\s*/, ""))}</a></li>`).join("")}</ol>
          </div>
          <div class="card">
            <div class="label">Luyện tập</div>
            <p class="small muted">${t.qids.length} câu liên quan · đã làm ${s.seen} · đúng ${s.ok}</p>
            <button class="btn primary block" id="knStudy">Học ${t.qids.length} câu này</button>
            ${wrongIn.length ? `<button class="btn block" id="knWrong">Ôn ${wrongIn.length} câu sai</button>` : ""}
          </div>
          ${t.nquiz || cardsOf(t.id).length ? `<div class="card">
            <div class="label">Tự kiểm tra</div>
            ${t.nquiz ? `<p class="small muted">Câu luyện tập trong bài (kiểm tra nhanh + từ đề): ${quizStat(t).done}/${t.nquiz} câu đã làm, đúng ${quizStat(t).ok}</p>` : ""}
            ${cardsOf(t.id).length ? `<a class="btn block" href="#/cards/${t.id}">Thẻ nhớ: ${cardsOf(t.id).length} thẻ${cardStats(cardsOf(t.id)).due ? ` · ${cardStats(cardsOf(t.id)).due} đến hạn` : ""}</a>` : ""}
          </div>` : ""}
        </aside>
      </div>
      <details class="card kn-qs"><summary>Danh sách ${t.qids.length} câu liên quan</summary><ul>${t.qids.map((q) => qrow(BY_ID.get(q))).join("")}</ul></details>
      <div class="kn-pager">${prev ? `<a class="btn ghost" href="#/learn/${prev.id}">← ${esc(prev.title)}</a>` : "<span></span>"}${next ? `<a class="btn ghost" href="#/learn/${next.id}">${esc(next.title)} →</a>` : ""}</div>`;
    mountWidgets(app); bindQuizzes(app);
    const label = `Chủ đề: ${t.title}`;
    $("#knStudy").onclick = () => studyFrom(t.qids, 0, label);
    if (wrongIn.length) $("#knWrong").onclick = () => studyFrom(wrongIn, 0, `Ôn sai: ${t.title}`);
    $$("a[data-q]", app).forEach((a) => (a.onclick = (e) => {
      e.preventDefault(); const q = +a.dataset.q;
      return t.qids.includes(q) ? studyFrom(t.qids, t.qids.indexOf(q), label) : studyFrom([q], 0, "Câu " + q);
    }));
    $$("[data-sec]").forEach((a) => (a.onclick = (e) => { e.preventDefault(); document.getElementById(a.dataset.sec)?.scrollIntoView({ behavior: "smooth", block: "start" }); }));
  }

  /* ---------- browse ---------- */
  function viewBrowse() {
    const st = viewBrowse.st = viewBrowse.st || { kw: "", d: 0, t: "", s: "" };
    const kw = st.kw.trim().toLowerCase();
    const list = QS.filter((q) => {
      if (st.d && q.domain !== st.d) return false;
      if (st.t && q.type !== st.t) return false;
      const s = stat(q.id);
      if (st.s === "new" && s) return false;
      if (st.s === "w" && s?.last !== "w") return false;
      if (st.s === "c" && s?.last !== "c") return false;
      if (st.s === "hard" && !isHard(q.id)) return false;
      if (st.s === "book" && !isBook(q.id)) return false;
      if (kw) {
        if (/^\d+$/.test(kw)) return String(q.id).startsWith(kw);
        return [...q.stem, ...q.options.map((o) => o.text), ...q.explanation, q.sol || "", ...(q.no || []).map((x) => x[1])].filter((x) => typeof x === "string").join(" ").toLowerCase().includes(kw);
      }
      return true;
    });
    if (st.s === "hard") list.sort((x, y) => byWrong(x.id, y.id));
    app.innerHTML = `
      <h1>Tra cứu câu hỏi</h1>
      <div class="card row">
        <input type="search" id="bkw" placeholder="Từ khóa trong đề, đáp án, giải thích, hoặc số câu" value="${esc(st.kw)}">
        <select id="bd"><option value="0">Mọi domain</option>${[1, 2, 3, 4].map((d) => `<option value="${d}" ${st.d === d ? "selected" : ""}>D${d}: ${DOMAIN_SHORT[d]}</option>`).join("")}</select>
        <select id="bt"><option value="">Mọi loại</option>${Object.entries(TYPES).map(([k, v]) => `<option value="${k}" ${st.t === k ? "selected" : ""}>${v}</option>`).join("")}</select>
        <select id="bs">${[["", "Mọi trạng thái"], ["new", "Chưa làm"], ["w", "Sai lần gần nhất"], ["hard", "Câu hay sai"], ["c", "Đúng lần gần nhất"], ["book", "Đánh dấu ⭐"]].map(([k, v]) => `<option value="${k}" ${st.s === k ? "selected" : ""}>${v}</option>`).join("")}</select>
        <span class="spacer"></span><button class="btn primary" id="bstudy" ${list.length ? "" : "disabled"}>Học ${list.length} câu này</button>
      </div>
      <div class="card"><div class="tbl-wrap"><table>
        <tr><th>Câu</th><th>Nội dung</th><th>Domain</th><th>Loại</th><th>Trạng thái</th></tr>
        ${list.map((q) => { const s = stat(q.id); return `<tr><td><a href="#" data-id="${q.id}">Q${q.id}</a>${isBook(q.id) ? " ⭐" : ""}</td><td class="small">${esc(firstLine(q))}${q.case ? ` <span class="badge">${q.case}</span>` : ""}</td><td class="small">D${q.domain}</td><td class="small">${TYPES[q.type]}</td>
          <td>${!s ? '<span class="muted small">Chưa làm</span>' : (s.last === "c" ? '<span class="pill ok">Đúng</span>' : '<span class="pill bad">Sai</span>') + ` <span class="small muted tnum">đúng ${s.c}/${s.n}</span>${isHard(q.id) && topPick(q) ? `<div class="small muted">${topPick(q)}</div>` : ""}`}</td></tr>`; }).join("") || `<tr><td colspan="5" class="empty">Không tìm thấy câu nào</td></tr>`}
      </table></div></div>`;
    const re = () => { const f = document.activeElement?.id; viewBrowse(); if (f) { const el = $("#" + f); el?.focus(); if (el?.type === "search") el.setSelectionRange(el.value.length, el.value.length); } };
    $("#bkw").oninput = (e) => { st.kw = e.target.value; clearTimeout(viewBrowse.h); viewBrowse.h = setTimeout(re, 200); };
    $("#bd").onchange = (e) => { st.d = +e.target.value; re(); };
    $("#bt").onchange = (e) => { st.t = e.target.value; re(); };
    $("#bs").onchange = (e) => { st.s = e.target.value; re(); };
    $("#bstudy").onclick = () => studyFrom(list.map((q) => q.id), 0);
    $$("[data-id]").forEach((a) => (a.onclick = (e) => { e.preventDefault(); const ids = list.map((q) => q.id); studyFrom(ids, ids.indexOf(+a.dataset.id)); }));
  }

  /* ---------- vocabulary: glossary page and tap-to-see meaning ---------- */
  const vocabOn = () => prefs.vocab !== false;
  const isKnown = (t) => P.vocab.includes(t);
  function toggleKnown(t) { P.vocab = isKnown(t) ? P.vocab.filter((x) => x !== t) : [...P.vocab, t]; saveP(); }
  const reEsc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const GL_FORM = new Map();
  const MINE = "Từ của tôi";
  const mineStat = new Map(); // term -> {n, ex, q}, computed once per term
  function rebuildGL() {
    const mine = (P.mine || []).filter((m) => m && m.t).map((m) => {
      const f = m.t.trim().toLowerCase().replace(/\s+/g, " ");
      const g = { t: m.t.trim(), vi: m.vi || "", note: m.note || "", cat: MINE, forms: /^[a-z]{3,}$/.test(f) && !f.endsWith("s") ? [f, f + "s"] : [f], mine: true };
      if (!mineStat.has(f)) mineStat.set(f, glStat(g));
      return Object.assign(g, mineStat.get(f));
    });
    GL = GL0.concat(mine);
    GL_FORM.clear();
    GL.forEach((g, i) => g.forms.forEach((f) => GL_FORM.set(f, i))); // the user's own words come last, so they win
    GL_RX = null;
  }
  function glStat(g) {
    const rx = glRx(g.forms); let n = 0, best = null;
    for (const q of QS) {
      rx.lastIndex = 0; if (!rx.test(qText(q))) continue;
      n++;
      for (const b of q.stem) {
        if (typeof b !== "string") continue;
        for (const sen of b.split(/\n|(?<=[.?!])\s+/)) {
          rx.lastIndex = 0;
          const w = sen.split(/\s+/).length;
          if (w >= 5 && w <= 40 && !/https?:|\|/.test(sen) && rx.test(sen)) { const sc = Math.abs(w - 16); if (!best || sc < best[0]) best = [sc, sen.replace(/^[•*✑\- ]+/, "").trim(), q.id]; }
        }
      }
    }
    return best ? { n, ex: best[1], q: best[2] } : { n };
  }
  const glRx = (forms) => new RegExp("(?<![\\w-])(" + forms.slice().sort((a, b) => b.length - a.length).map(reEsc).join("|") + ")(?![\\w-])", "gi");
  let GL_RX = null; // built lazily: underline regex over non-basic, not-yet-known terms
  const glRxReset = () => { GL_RX = null; };
  function vocabMark(root, sel) {
    if (!root || !vocabOn() || !GL.length) return;
    if (!GL_RX) { const f = GL.flatMap((g) => (g.basic || isKnown(g.t) ? [] : g.forms)); GL_RX = f.length ? glRx(f) : /(?!)/g; }
    const seen = new Set();
    const targets = $$(sel || ".stem p, .opt > span:last-child, .ix-label, table.yn td, .dd-label", root);
    for (const el of targets) {
      const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, { acceptNode: (n) => (n.parentElement.closest("a, code, .vw, .ix-fix, select, .cs-vi, .tr, .kw-n") ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT) });
      const nodes = []; while (walker.nextNode()) nodes.push(walker.currentNode);
      for (const node of nodes) {
        const text = node.nodeValue; let last = 0, frag = null;
        GL_RX.lastIndex = 0;
        for (let m; (m = GL_RX.exec(text));) {
          const i = GL_FORM.get(m[0].toLowerCase());
          if (i == null || seen.has(i)) continue; // underline the first occurrence only, to keep the text readable
          seen.add(i); frag = frag || document.createDocumentFragment();
          frag.append(text.slice(last, m.index));
          const sp = document.createElement("span"); sp.className = GL[i].mine ? "vw mine" : "vw"; sp.dataset.g = i; sp.tabIndex = 0; sp.textContent = m[0];
          frag.append(sp); last = m.index + m[0].length;
        }
        if (frag) { frag.append(text.slice(last)); node.replaceWith(frag); }
      }
    }
  }
  let vpopFor = null;
  function hideVpop() { const p = $("#vpop"); if (p) p.hidden = true; vpopFor = null; }
  function showVpop(el) {
    const g = GL[+el.dataset.g]; if (!g) return;
    let p = $("#vpop");
    if (!p) { p = document.createElement("div"); p.id = "vpop"; p.className = "vpop"; p.setAttribute("role", "dialog"); }
    const host = el.closest("dialog[open]") || document.body;
    if (p.parentNode !== host) host.append(p);
    if (vpopFor === el && !p.hidden) return hideVpop();
    vpopFor = el;
    p.innerHTML = `<div class="vp-term">${esc(g.t)}${g.t.toLowerCase() !== el.textContent.toLowerCase() ? ` <span class="muted small">(${esc(el.textContent)})</span>` : ""}</div>
      <div class="vp-vi">${esc(g.vi)}</div>${g.note ? `<div class="vp-note">${inl(g.note)}</div>` : ""}
      <div class="vp-act"><a href="#/vocab/${encodeURIComponent(g.t)}">📖 Từ điển</a><span class="spacer"></span>${g.mine
        ? `<button class="btn sm" data-vedit>✎ Sửa</button><button class="btn sm" data-vdel>Xóa</button>`
        : `<button class="btn sm" data-vknown>✓ Đã thuộc, bỏ gạch chân</button>`}</div>${g.mine ? `<div class="vp-mine small">Từ của tôi</div>` : ""}`;
    p.hidden = false;
    const r = el.getBoundingClientRect(), w = Math.min(340, innerWidth - 16);
    p.style.width = w + "px";
    p.style.left = Math.max(8, Math.min(r.left, innerWidth - w - 8)) + "px";
    const below = r.bottom + 8 + p.offsetHeight < innerHeight || r.top < p.offsetHeight + 8;
    p.style.top = (below ? r.bottom + 6 : r.top - p.offsetHeight - 6) + "px";
    if (g.mine) {
      $("[data-vedit]", p).onclick = () => { hideVpop(); openAdd(g.t); };
      $("[data-vdel]", p).onclick = () => { hideVpop(); delMine(g.t); };
      return;
    }
    $("[data-vknown]", p).onclick = () => {
      toggleKnown(g.t); glRxReset(); hideVpop();
      $$(`.vw[data-g="${GL.indexOf(g)}"]`).forEach((s) => s.replaceWith(document.createTextNode(s.textContent)));
      toast(`Đã đánh dấu thuộc: ${g.t}`);
    };
  }
  // capture phase: a tap on an underlined word inside an answer button shows the meaning instead of choosing the answer
  document.addEventListener("click", (e) => {
    // finishing a text selection inside an answer button must not choose that answer
    const sel = getSelection();
    if (sel && !sel.isCollapsed && e.target.closest(".opt") && e.target.closest(".opt").contains(sel.anchorNode)) { e.stopPropagation(); return; }
    const w = e.target.closest(".vw");
    if (w) { e.preventDefault(); e.stopPropagation(); showVpop(w); return; }
    if (!e.target.closest("#vpop")) hideVpop();
  }, true);
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && $("#vpop") && !$("#vpop").hidden) { hideVpop(); return; }
    if (e.key === "Enter" && e.target.matches?.(".vw")) { e.preventDefault(); e.stopPropagation(); showVpop(e.target); }
  }, true);
  window.addEventListener("resize", hideVpop);
  document.addEventListener("scroll", (e) => { if (!e.target.closest?.("#vpop")) hideVpop(); }, true);

  /* keywords that decide the answer (knowledge/keywords.md): highlighted in the question, explained after checking */
  const kwListHtml = (q) => (q.kw ? `<div class="label">🔑 Từ khóa quyết định đáp án</div>
    <ol class="kw-list">${q.kw.map(([p, n]) => `<li><mark class="kw">${esc(p)}</mark> <span class="kw-arrow">→</span> ${inl(n)}</li>`).join("")}</ol>` : "");
  function kwMark(root, q, explained) {
    if (!root) return;
    const targets = $$(".stem p, .opt > span:last-child, .ix-label, table.yn td, .dd-label", root);
    q.kw.forEach(([phrase], n) => {
      const rx = new RegExp(phrase.trim().split(/\s+/).map(reEsc).join("\\s+"), "i");
      for (const el of targets) {
        const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, { acceptNode: (x) => (x.parentElement.closest("a, code, mark.kw, .ix-fix, select, .tr") ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT) });
        for (let node; (node = walker.nextNode());) {
          const m = rx.exec(node.nodeValue);
          if (!m) continue;
          const hit = node.splitText(m.index); hit.splitText(m[0].length);
          const mk = document.createElement("mark");
          mk.className = explained ? "kw" : "kw hint"; mk.dataset.n = n + 1; mk.tabIndex = 0; mk.textContent = hit.nodeValue;
          // the number is its own element, so the keyword stays tappable even when every word in it is a vocabulary word
          const sup = document.createElement("sup"); sup.className = "kw-n"; sup.textContent = n + 1; sup.title = "Bấm để xem vì sao đây là từ khóa"; mk.append(sup);
          hit.replaceWith(mk);
          return; // first occurrence only
        }
      }
    });
  }
  let kwFor = null;
  function hideKwPop() { const p = $("#kwpop"); if (p) p.hidden = true; kwFor = null; }
  function showKwPop(el) {
    const q = S && BY_ID.get(S.ids[S.idx]), kw = q && q.kw && q.kw[+el.dataset.n - 1];
    if (!kw) return;
    let p = $("#kwpop");
    if (!p) { p = document.createElement("div"); p.id = "kwpop"; p.className = "vpop kwpop"; p.style.position = "absolute"; p.setAttribute("role", "dialog"); document.body.append(p); }
    if (kwFor === el && !p.hidden) return hideKwPop();
    kwFor = el; hideVpop();
    p.innerHTML = el.classList.contains("hint")
      ? `<div class="vp-term">🔑 Từ khóa ${el.dataset.n}</div><div>Cụm từ này quyết định đáp án. Thử nghĩ xem nó chọn hay loại đáp án nào.</div><div class="vp-note">Giải thích hiện sau khi kiểm tra.</div>`
      : `<div class="vp-term">🔑 ${esc(kw[0])}</div><div>${inl(kw[1])}</div>`;
    p.hidden = false;
    const r = el.getBoundingClientRect(), w = Math.min(340, innerWidth - 16);
    p.style.width = w + "px";
    p.style.left = Math.max(scrollX + 8, Math.min(r.left + scrollX, scrollX + innerWidth - w - 8)) + "px";
    const below = r.bottom + 8 + p.offsetHeight < innerHeight || r.top < p.offsetHeight + 8;
    p.style.top = (below ? r.bottom + scrollY + 6 : r.top + scrollY - p.offsetHeight - 6) + "px";
  }
  // capture phase, like the vocabulary popover: a tap on a highlighted keyword inside an answer button explains it instead of choosing the answer
  document.addEventListener("click", (e) => {
    const k = e.target.closest("mark.kw[data-n]");
    if (k && !e.target.closest(".vw")) { e.preventDefault(); e.stopPropagation(); showKwPop(k); return; }
    if (!e.target.closest("#kwpop")) hideKwPop();
  }, true);
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && $("#kwpop") && !$("#kwpop").hidden) { hideKwPop(); return; }
    if (e.key === "Enter" && e.target.matches?.("mark.kw[data-n]")) { e.preventDefault(); e.stopPropagation(); showKwPop(e.target); }
  }, true);
  window.addEventListener("resize", hideKwPop);

  /* the user's own words: select text in a question -> "Thêm vào từ điển" */
  let selH = null;
  function selBtn() {
    let b = $("#selAdd");
    if (!b) {
      b = document.createElement("button"); b.id = "selAdd"; b.className = "btn primary sm sel-add"; b.hidden = true; b.textContent = "＋ Thêm vào từ điển";
      b.addEventListener("mousedown", (e) => e.preventDefault()); // keep the selection
      b.onclick = () => { const t = b.dataset.t; hideSelBtn(); getSelection().removeAllRanges(); openAdd(t); };
      document.body.append(b);
    }
    return b;
  }
  function hideSelBtn() { const b = $("#selAdd"); if (b) b.hidden = true; }
  function selCheck() {
    const sel = getSelection();
    if (!sel || sel.isCollapsed || !sel.rangeCount) return hideSelBtn();
    const r = sel.getRangeAt(0), a = r.commonAncestorContainer, el = a.nodeType === 1 ? a : a.parentElement;
    const txt = sel.toString().replace(/\s+/g, " ").trim().replace(/^[^\w]+|[^\w)]+$/g, "");
    if (!el || !el.closest("#qcard, #caseBody") || el.closest("textarea, input, .dd-pool, .dd-area .dd-slot") || txt.length < 2 || txt.length > 80 || !/[a-z]/i.test(txt) || txt.split(" ").length > 8) return hideSelBtn();
    const rc = r.getBoundingClientRect(), b = selBtn(), host = el.closest("dialog[open]") || document.body;
    if (b.parentNode !== host) host.append(b);
    b.dataset.t = txt; b.hidden = false;
    b.style.left = Math.max(8, Math.min(rc.left, innerWidth - b.offsetWidth - 8)) + "px";
    b.style.top = Math.min(rc.bottom + 8, innerHeight - 44) + "px";
  }
  document.addEventListener("selectionchange", () => { clearTimeout(selH); selH = setTimeout(selCheck, 300); });

  function addDlg() {
    let d = $("#vaddDlg");
    if (d) return d;
    d = document.createElement("dialog"); d.id = "vaddDlg"; d.className = "dlg small";
    d.innerHTML = `<form id="vaddForm">
      <div class="dlg-head"><h3 id="vaddTitle">Thêm vào từ điển</h3><button class="icon-btn" type="button" data-close aria-label="Đóng">✕</button></div>
      <div class="dlg-body vadd">
        <label>Từ hoặc cụm từ tiếng Anh<input name="t" required maxlength="80" autocomplete="off"></label>
        <label>Nghĩa tiếng Việt<input name="vi" required maxlength="200" autocomplete="off" placeholder="vd: đảm bảo"></label>
        <div id="vaddHint" class="small"></div>
        <label><span>Ghi chú <span class="muted">(không bắt buộc)</span></span><input name="note" maxlength="300" autocomplete="off" placeholder="vd: hay đi với ..."></label>
      </div>
      <div class="dlg-foot"><button type="button" class="btn ghost" data-close>Hủy</button><button class="btn primary" type="submit">Lưu</button></div></form>`;
    document.body.append(d);
    const f = $("#vaddForm", d);
    f.t.oninput = () => addHint(f);
    f.onsubmit = (e) => { e.preventDefault(); saveMine(f.t.value, f.vi.value, f.note.value, d.dataset.edit); d.close(); };
    return d;
  }
  function addHint(f) {
    const t = f.t.value.replace(/\s+/g, " ").trim(), lo = t.toLowerCase(), h = $("#vaddHint");
    const same = GL_FORM.has(lo) ? GL[GL_FORM.get(lo)] : null;
    const parts = []; const seen = new Set();
    if (lo) { const rx = glRx(GL0.flatMap((g) => g.forms)); for (const m of lo.matchAll(rx)) { const i = GL_FORM.get(m[0]); const g = GL[i]; if (g && !seen.has(g.t) && g !== same) { seen.add(g.t); parts.push(`<b>${esc(g.t)}</b> = ${esc(g.vi)}`); } } }
    h.innerHTML = (same && !same.mine && f.closest("dialog").dataset.edit === "" ? `<div class="vadd-same">Từ này đã có trong từ điển: <b>${esc(same.t)}</b> = ${esc(same.vi)}. Lưu lại thì nó được gạch chân như từ của bạn, với nghĩa bạn ghi.</div>` : "")
      + (parts.length ? `<div class="muted">Gợi ý từ trong từ điển: ${parts.join(" · ")}</div>` : "")
      + (t ? `<div><a href="https://translate.google.com/?sl=en&tl=vi&op=translate&text=${encodeURIComponent(t)}" target="_blank" rel="noopener">Tra Google Dịch ↗</a></div>` : "");
  }
  function openAdd(term) {
    const d = addDlg(), f = $("#vaddForm", d);
    const lo = String(term || "").toLowerCase();
    const mine = (P.mine || []).find((m) => m.t.toLowerCase() === lo);
    const base = !mine && GL_FORM.has(lo) ? GL[GL_FORM.get(lo)] : null;
    d.dataset.edit = mine ? mine.t : "";
    $("#vaddTitle", d).textContent = mine ? "Sửa từ của tôi" : "Thêm vào từ điển";
    f.t.value = mine ? mine.t : term || "";
    f.vi.value = mine ? mine.vi : base ? base.vi : "";
    f.note.value = mine ? mine.note || "" : base?.note || "";
    addHint(f);
    d.showModal();
    (f.t.value ? f.vi : f.t).focus();
  }
  function saveMine(t, vi, note, edit) {
    t = t.replace(/\s+/g, " ").trim(); vi = vi.trim(); note = note.trim();
    if (!t || !vi) return;
    P.mine = (P.mine || []).filter((m) => m.t.toLowerCase() !== t.toLowerCase() && (!edit || m.t !== edit));
    P.mine.push({ t, vi, note, at: Date.now() });
    if (isKnown(t)) P.vocab = P.vocab.filter((x) => x !== t);
    mineStat.delete(t.toLowerCase());
    saveP(); rebuildGL(); refreshVocabViews();
    toast(edit ? `Đã sửa: ${t}` : `Đã thêm vào từ điển: ${t}`);
  }
  async function delMine(t) {
    if (!(await confirmBox(`Xóa "${t}" khỏi từ của tôi?`))) return;
    P.mine = (P.mine || []).filter((m) => m.t !== t);
    saveP(); rebuildGL(); refreshVocabViews(); toast(`Đã xóa: ${t}`);
  }
  function refreshVocabViews() {
    const h = location.hash;
    if (S && (h.startsWith("#/quiz") || S.lab)) { const y = scrollY; viewQuiz(); scrollTo(0, y); }
    else if (h.startsWith("#/vocab")) viewVocab("");
    if ($("#caseDlg").open && $("#caseBody").dataset.case) openCase($("#caseBody").dataset.case, true);
  }

  const qText = (q) => [...q.stem.filter((x) => typeof x === "string"), ...q.options.map((o) => o.text),
    ...(q.ix ? (q.ix.items || []).flatMap((it) => [it.label || "", ...(it.options || [])]) : []), ...(q.ix ? [...(q.ix.options || []), ...(q.ix.pool || [])] : [])].join("\n");
  const glQids = (g) => { const rx = glRx(g.forms); return QS.filter((q) => { rx.lastIndex = 0; return rx.test(qText(q)); }).map((q) => q.id); };
  function viewVocab(focus) {
    const st = viewVocab.st = viewVocab.st || { kw: "", cat: "", show: "", sort: "n", hide: false };
    if (focus) { st.kw = focus; st.cat = ""; st.show = ""; }
    const cats = [...new Set(GL.map((g) => g.cat))].sort((a, b) => (b === MINE) - (a === MINE));
    const nMine = GL.length - GL0.length;
    app.innerHTML = `
      <p class="crumb small"><a href="#/study">Học</a> › Từ vựng đề thi</p>
      <div class="row"><h1 style="margin:0">Từ vựng đề thi AZ-140</h1><span class="spacer"></span><button class="btn primary" id="vadd">＋ Thêm từ của tôi</button></div>
      <p class="muted">${GL0.length} từ và cụm từ tiếng Anh lấy từ ${QS.length} câu hỏi${nMine ? `, cộng ${nMine} từ bạn tự thêm` : ""}, kèm nghĩa tiếng Việt và một câu ví dụ trong đề. Khi làm bài, các từ này được gạch chân chấm trong câu hỏi, bấm vào để xem nghĩa. Từ đã đánh dấu thuộc sẽ không gạch chân nữa. Gặp từ chưa có: bôi đen từ đó trong câu hỏi rồi bấm "Thêm vào từ điển", hoặc bấm "Thêm từ của tôi" ở đây.</p>
      <div class="card vocab-ctl">
        <div class="row"><input type="search" id="vkw" placeholder="Tìm từ tiếng Anh hoặc nghĩa tiếng Việt" value="${esc(st.kw)}">
          <select id="vshow">${[["", "Tất cả"], ["new", "Chưa thuộc"], ["known", "Đã thuộc"]].map(([k, v]) => `<option value="${k}" ${st.show === k ? "selected" : ""}>${v}</option>`).join("")}</select>
          <select id="vsort">${[["n", "Hay gặp nhất"], ["az", "A → Z"], ["cat", "Theo nhóm"]].map(([k, v]) => `<option value="${k}" ${st.sort === k ? "selected" : ""}>${v}</option>`).join("")}</select>
          <label class="chip"><input type="checkbox" id="vhide" ${st.hide ? "checked" : ""}>Ẩn nghĩa để tự kiểm tra</label></div>
        <div class="chips" style="margin-top:8px">${[["", "Mọi nhóm"], ...cats.map((c) => [c, c])].map(([k, v]) => `<label class="chip"><input type="radio" name="vcat" value="${esc(k)}" ${st.cat === k ? "checked" : ""}>${esc(v)} <span class="n">${k ? GL.filter((g) => g.cat === k).length : GL.length}</span></label>`).join("")}</div>
      </div>
      <div class="row small" style="margin:6px 2px"><span id="vinfo" class="muted"></span><span class="spacer"></span><span class="muted">Đã thuộc <b id="vknownN">${P.vocab.length}</b>/${GL.length}</span></div>
      <div id="vlist" class="vlist"></div>`;
    const exHtml = (g) => g.ex.split(glRx(g.forms)).map((x, j) => (j % 2 ? `<mark>${esc(x)}</mark>` : esc(x))).join("");
    const list = () => {
      const kw = st.kw.trim().toLowerCase();
      const L = GL.map((g, i) => ({ g, i })).filter(({ g }) => (!st.cat || g.cat === st.cat) && (st.show !== "new" || !isKnown(g.t)) && (st.show !== "known" || isKnown(g.t))
        && (!kw || g.t.toLowerCase().includes(kw) || (g.alt || []).some((a) => a.toLowerCase().includes(kw)) || g.vi.toLowerCase().includes(kw)));
      if (st.sort === "n") L.sort((a, b) => b.g.n - a.g.n);
      else if (st.sort === "az") L.sort((a, b) => a.g.t.localeCompare(b.g.t));
      else L.sort((a, b) => cats.indexOf(a.g.cat) - cats.indexOf(b.g.cat));
      if (kw) L.sort((a, b) => (b.g.t.toLowerCase() === kw) - (a.g.t.toLowerCase() === kw)); // exact match first
      $("#vinfo").textContent = `${L.length} mục`;
      $("#vlist").innerHTML = L.map(({ g, i }) => `<div class="vrow${isKnown(g.t) ? " known" : ""}${st.hide ? " hide" : ""}">
          <div class="vr-main">
            <div class="vr-term"><b>${esc(g.t)}</b>${g.mine ? ' <span class="badge mine">Từ của tôi</span>' : ""}${g.alt ? ` <span class="muted small">· ${g.alt.map(esc).join(" · ")}</span>` : ""}</div>
            <div class="vr-vi" ${st.hide ? 'title="Bấm để hiện nghĩa"' : ""}>${esc(g.vi)}</div>
            ${g.note ? `<div class="vr-note small">${inl(g.note)}</div>` : ""}
            ${g.ex ? `<div class="vr-ex small">“${exHtml(g)}” <a href="#" data-q="${g.q}">Q${g.q}</a></div>` : ""}
          </div>
          <div class="vr-side">
            <button class="btn sm ghost" data-qs="${i}" title="Học các câu có từ này">${g.n} câu</button>
            <label class="chip sm"><input type="checkbox" data-known="${i}" ${isKnown(g.t) ? "checked" : ""}>Đã thuộc</label>
            ${g.mine ? `<div class="row"><button class="btn sm ghost" data-edit="${i}">✎ Sửa</button><button class="btn sm ghost" data-del="${i}">Xóa</button></div>` : ""}
          </div></div>`).join("") || `<div class="card empty">Không tìm thấy từ nào. Thử từ khác, hoặc chọn "Mọi nhóm".</div>`;
    };
    list();
    $("#vkw").oninput = (e) => { st.kw = e.target.value; clearTimeout(viewVocab.h); viewVocab.h = setTimeout(list, 150); };
    $("#vshow").onchange = (e) => { st.show = e.target.value; list(); };
    $("#vsort").onchange = (e) => { st.sort = e.target.value; list(); };
    $("#vhide").onchange = (e) => { st.hide = e.target.checked; list(); };
    $$("input[name=vcat]").forEach((r) => (r.onchange = () => { st.cat = r.value; list(); }));
    $("#vadd").onclick = () => openAdd("");
    $("#vlist").onclick = (e) => {
      const t = e.target;
      if (t.matches("[data-known]")) { toggleKnown(GL[+t.dataset.known].t); glRxReset(); t.closest(".vrow").classList.toggle("known", t.checked); $("#vknownN").textContent = P.vocab.length; return; }
      if (t.closest("[data-edit]")) return openAdd(GL[+t.closest("[data-edit]").dataset.edit].t);
      if (t.closest("[data-del]")) return delMine(GL[+t.closest("[data-del]").dataset.del].t);
      if (t.closest(".vrow.hide .vr-vi")) { t.closest(".vr-vi").classList.toggle("show"); return; }
      const q = t.closest("[data-q]");
      if (q) { e.preventDefault(); return studyFrom([+q.dataset.q], 0, "Từ vựng"); }
      const qs = t.closest("[data-qs]");
      if (qs) { const g = GL[+qs.dataset.qs]; return studyFrom(glQids(g), 0, `Từ vựng: ${g.t}`); }
    };
  }

  route();
})();
