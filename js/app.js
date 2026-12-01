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
  const AUTO = new Set(["MCQ", "MULTI", "YESNO"]);
  const PASS = 70;

  /* ---------- storage ---------- */
  const KEY = "az140.progress.v1";
  const SKEY = "az140.session.v1";
  const PKEY = "az140.prefs.v1";
  const load = (k, d) => { try { const v = JSON.parse(localStorage.getItem(k)); return v ?? d; } catch { return d; } };
  const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* storage unavailable */ } };
  const drop = (k) => { try { localStorage.removeItem(k); } catch { /* ignore */ } };

  let P = Object.assign({ stats: {}, bookmarks: [], exams: [] }, load(KEY, {}));
  let S = load(SKEY, null); // active session
  let prefs = Object.assign({ theme: "", study: null, exam: null }, load(PKEY, {}));
  const saveP = () => save(KEY, P);
  const saveS = () => (S ? save(SKEY, S) : drop(SKEY));
  const savePrefs = () => save(PKEY, prefs);

  const stat = (id) => P.stats[id];
  function record(id, ok) {
    const s = P.stats[id] || { n: 0, c: 0 };
    s.n += 1; if (ok) s.c += 1; s.last = ok ? "c" : "w"; s.t = Date.now();
    P.stats[id] = s; saveP();
  }
  const isBook = (id) => P.bookmarks.includes(id);
  function toggleBook(id) {
    P.bookmarks = isBook(id) ? P.bookmarks.filter((x) => x !== id) : [...P.bookmarks, id];
    saveP();
  }
  const wrongIds = () => QS.filter((q) => stat(q.id)?.last === "w").map((q) => q.id);

  /* ---------- helpers ---------- */
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const app = $("#app");
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const linkify = (s) => esc(s).replace(/https?:\/\/[^\s<)]+[^\s<).,;:]/g, (u) => `<a href="${u}" target="_blank" rel="noopener">${u}</a>`);
  const blocks = (arr) => (arr || []).map((b) => (typeof b === "string" ? `<p>${linkify(b)}</p>` : `<img class="zoom" src="${esc(b.img)}" alt="exhibit">`)).join("");
  // Mini Markdown for the Vietnamese solutions: paragraphs, "- " / "1. " lists, **bold**, `code`.
  const inl = (t) => String(t).split(/(`[^`]+`)/).map((seg, i) => i % 2 ? `<code>${esc(seg.slice(1, -1))}</code>`
    : esc(seg).replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>").replace(/(^|[^*\w])\*([^*\s][^*]*?)\*(?!\w)/g, "$1<em>$2</em>")).join("");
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
  function solHtml(q) {
    const orig = q.explanation.length ? blocks(q.explanation) : '<p class="muted">Tài liệu gốc không có giải thích cho câu này.</p>';
    const oldRefs = (q.refs || []).filter((u) => !(q.solRefs || []).includes(u));
    const refs = [...(q.solRefs || []), ...oldRefs];
    const refList = refs.length ? `<div class="label">Tài liệu Microsoft Learn</div><ul class="refs">${refs.map((u) => `<li><a href="${esc(u)}" target="_blank" rel="noopener">${esc(learnTitle(u))}</a></li>`).join("")}</ul>` : "";
    if (!q.sol) return `<div class="label">Giải thích</div><div class="expl">${orig}</div>${refList}`;
    const warn = q.warn ? `<div class="sol-warn"><strong>⚠ Lưu ý về đáp án:</strong> ${inl(q.warn)}${q.origAnswer ? ` <span class="muted">(Đáp án gốc: ${esc(q.origAnswer.join(", "))})</span>` : ""}</div>` : "";
    const topics = (q.topics || []).filter((t) => KN_BY.has(t));
    const kn = topics.length ? `<div class="label">Kiến thức liên quan</div><div class="kn-links">${topics.map((t) => `<a class="chip" href="#/learn/${t}">📘 ${esc(KN_BY.get(t).title)}</a>`).join("")}</div>` : "";
    return `<div class="label">Lời giải</div>${warn}<div class="sol">${md(q.sol)}</div>${kn}${refList}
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

  /* ---------- theme ---------- */
  function applyTheme() { if (prefs.theme) document.documentElement.dataset.theme = prefs.theme; else delete document.documentElement.dataset.theme; }
  $("#themeBtn").onclick = () => {
    const dark = prefs.theme ? prefs.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
    prefs.theme = dark ? "light" : "dark"; savePrefs(); applyTheme();
  };
  applyTheme();

  /* ---------- global UI: lightbox, case dialog ---------- */
  document.addEventListener("click", (e) => {
    const z = e.target.closest("img.zoom");
    if (z) { const lb = $("#lightbox"); $("img", lb).src = z.src; lb.hidden = false; return; }
    if (e.target.closest("#lightbox")) { $("#lightbox").hidden = true; return; }
    const c = e.target.closest("[data-close]");
    if (c) c.closest("dialog").close();
    const cs = e.target.closest("[data-case]");
    if (cs) openCase(cs.dataset.case);
  });
  function openCase(name) {
    $("#caseTitle").textContent = "Case study: " + name;
    $("#caseBody").innerHTML = DATA.cases[name] || "<p>Không có nội dung.</p>";
    $("#caseDlg").showModal(); $("#caseBody").scrollTop = 0;
  }

  /* ---------- router ---------- */
  let timerH = null;
  function route() {
    clearInterval(timerH);
    const h = location.hash.replace(/^#\/?/, "");
    const [view, arg] = h.split("/");
    $$(".nav a").forEach((a) => a.classList.toggle("on", a.dataset.nav === (view || "home") || (view === "quiz" && S && a.dataset.nav === S.mode)));
    window.scrollTo(0, 0);
    if (view === "study" || view === "exam") return viewSetup(view);
    if (view === "quiz") return S ? viewQuiz() : go("");
    if (view === "result") return S && S.submitted ? viewResult() : go("");
    if (view === "browse") return viewBrowse(arg);
    if (view === "learn") return viewLearn(arg);
    return viewHome();
  }
  const go = (h) => { if (location.hash === "#/" + h) route(); else location.hash = "#/" + h; };
  window.addEventListener("hashchange", route);

  /* ---------- home ---------- */
  function viewHome() {
    const seen = QS.filter((q) => stat(q.id));
    const corr = seen.filter((q) => stat(q.id).last === "c").length;
    const wrong = wrongIds().length;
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
        <button class="btn lg" data-q="book" ${P.bookmarks.length ? "" : "disabled"}>Ôn câu đánh dấu</button>
        <button class="btn lg" data-q="exam50">Thi thử 50 câu · 100 phút</button>
        <a class="btn lg ghost" href="#/browse">Tra cứu câu hỏi</a>
      </div>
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
    if (resume) {
      $("#resume").onclick = () => go("quiz");
      $("#discard").onclick = async () => { if (await confirmBox("Bỏ phiên đang làm dở? Câu trả lời trong phiên này sẽ mất.")) { S = null; saveS(); route(); } };
    }
    $$("[data-q]").forEach((b) => (b.onclick = () => quick(b.dataset.q)));
    $$("[data-dom]").forEach((a) => (a.onclick = (e) => { e.preventDefault(); prefs.study = Object.assign(defaultCfg("study"), { domains: [+a.dataset.dom] }); savePrefs(); go("study"); }));
    $("#exp").onclick = () => {
      const blob = new Blob([JSON.stringify(P, null, 1)], { type: "application/json" });
      const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "az140-tien-do.json"; a.click(); URL.revokeObjectURL(a.href);
    };
    $("#imp").onchange = async (e) => {
      const f = e.target.files[0]; if (!f) return;
      try { const d = JSON.parse(await f.text()); if (!d || typeof d.stats !== "object") throw 0; P = Object.assign({ stats: {}, bookmarks: [], exams: [] }, d); saveP(); toast("Đã nhập tiến độ"); route(); }
      catch { toast("File không hợp lệ"); }
    };
    $("#reset").onclick = async () => { if (await confirmBox("Xóa toàn bộ tiến độ, câu đánh dấu và lịch sử thi? Không hoàn tác được.")) { P = { stats: {}, bookmarks: [], exams: [] }; saveP(); route(); } };
  }

  function quick(kind) {
    if (kind === "study-new") return startSession("study", Object.assign(defaultCfg("study"), { source: "new" }));
    if (kind === "wrong") return startSession("study", Object.assign(defaultCfg("study"), { source: "wrong" }));
    if (kind === "book") return startSession("study", Object.assign(defaultCfg("study"), { source: "book" }));
    if (kind === "exam50") return startSession("exam", defaultCfg("exam"));
  }

  /* ---------- setup ---------- */
  function defaultCfg(mode) {
    return {
      domains: [1, 2, 3, 4], types: Object.keys(TYPES), source: "all", cases: "include", kw: "",
      order: mode === "exam" ? "random" : "id", count: mode === "exam" ? 50 : 0, minutes: 100, weighted: true,
    };
  }
  function filterPool(cfg) {
    const kw = (cfg.kw || "").trim().toLowerCase();
    const wrong = new Set(wrongIds());
    return QS.filter((q) => {
      if (!cfg.domains.includes(q.domain) || !cfg.types.includes(q.type)) return false;
      if (cfg.cases === "exclude" && q.case) return false;
      if (cfg.cases === "only" && !q.case) return false;
      if (cfg.source === "new" && stat(q.id)) return false;
      if (cfg.source === "wrong" && !wrong.has(q.id)) return false;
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
    if (cfg.order === "random") pool = shuffle(pool); else pool.sort((a, b) => a.id - b.id);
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
      <form class="card" id="cfg">
        <fieldset><legend>Domain</legend><div class="chips">
          ${[1, 2, 3, 4].map((d) => `<label class="chip"><input type="checkbox" name="domains" value="${d}" ${cfg.domains.includes(d) ? "checked" : ""}>D${d}: ${DOMAIN_SHORT[d]} <span class="n">${cnt((q) => q.domain === d)}</span></label>`).join("")}
        </div></fieldset>
        <fieldset><legend>Loại câu</legend><div class="chips">
          ${Object.entries(TYPES).map(([k, v]) => `<label class="chip"><input type="checkbox" name="types" value="${k}" ${cfg.types.includes(k) ? "checked" : ""}>${v} <span class="n">${cnt((q) => q.type === k)}</span></label>`).join("")}
        </div><div class="row small" style="margin-top:6px"><a href="#" id="allTypes">Chọn tất cả loại</a></div></fieldset>
        <div class="grid g2">
          <fieldset><legend>Nguồn câu hỏi</legend><div class="chips">
            ${[["all", "Tất cả"], ["new", "Chưa làm"], ["wrong", `Câu sai (${wrongIds().length})`], ["book", `Đánh dấu ⭐ (${P.bookmarks.length})`]].map(([k, v]) => `<label class="chip"><input type="radio" name="source" value="${k}" ${cfg.source === k ? "checked" : ""}>${v}</label>`).join("")}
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
          <fieldset><legend>Phân bổ</legend><label class="chip"><input type="checkbox" name="weighted" ${cfg.weighted ? "checked" : ""}>Chia số câu theo trọng số domain của đề thật</label></fieldset>` : ""}
        </div>
        <div class="row" style="margin-top:6px"><span id="poolInfo" class="match"></span><span class="spacer"></span>
          <button type="button" class="btn ghost" id="resetCfg">Mặc định</button>
          <button type="submit" class="btn primary lg" id="go">${exam ? "Bắt đầu thi" : "Bắt đầu học"}</button></div>
      </form>`;
    const form = $("#cfg");
    const read = () => {
      const fd = new FormData(form);
      return {
        domains: fd.getAll("domains").map(Number), types: fd.getAll("types"), source: fd.get("source"), cases: fd.get("cases"),
        order: fd.get("order"), kw: fd.get("kw") || "", count: Math.max(0, +fd.get("count") || 0),
        minutes: Math.max(1, +fd.get("minutes") || cfg.minutes), weighted: exam ? fd.get("weighted") === "on" : cfg.weighted,
      };
    };
    const upd = () => {
      const c = read(), n = filterPool(c).length, take = c.count > 0 ? Math.min(c.count, n) : n;
      $("#poolInfo").textContent = n ? `${n} câu phù hợp, sẽ làm ${take} câu` : "Không có câu nào phù hợp";
      $("#go").disabled = !n; prefs[mode] = c; savePrefs();
    };
    form.oninput = upd; form.onchange = upd; upd();
    $("#allTypes").onclick = (e) => { e.preventDefault(); $$("input[name=types]", form).forEach((i) => (i.checked = true)); upd(); };
    $("#resetCfg").onclick = () => { prefs[mode] = null; savePrefs(); viewSetup(mode); };
    form.onsubmit = (e) => { e.preventDefault(); startSession(mode, read()); };
  }

  async function startSession(mode, cfg) {
    if (S && !S.submitted && !(await confirmBox("Bạn đang có một phiên làm dở. Bắt đầu phiên mới sẽ bỏ phiên đó. Tiếp tục?"))) return;
    const ids = pickIds(mode, cfg);
    if (!ids.length) return toast("Không có câu nào phù hợp");
    const now = Date.now();
    const title = mode === "exam" ? `Thi thử ${ids.length} câu` : ({ new: "Câu chưa làm", wrong: "Ôn câu sai", book: "Câu đánh dấu" }[cfg.source] || "Học") + ` (${ids.length} câu)`;
    S = { mode, title, ids, idx: 0, ans: {}, flags: [], start: now, deadline: mode === "exam" ? now + cfg.minutes * 60000 : 0, submitted: false };
    saveS(); go("quiz");
  }

  /* ---------- quiz ---------- */
  const A = (id) => (S.ans[id] = S.ans[id] || { sel: [], note: "", done: false, self: null });
  const reviewing = () => S.mode === "exam" && S.submitted;
  const showKey = (id) => (S.mode === "study" ? A(id).done : S.submitted);

  function palClass(id) {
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
    const id = S.ids[S.idx], q = BY_ID.get(id), a = A(id);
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
        <a class="btn ghost" href="#/">← Tổng quan</a>
        <b>${esc(S.title)}</b>${reviewing() ? ' <span class="pill warn">Xem lại</span>' : ""}
        <span class="spacer"></span>
        ${exam && !S.submitted ? `<span class="timer tnum" id="timer">--:--</span><button class="btn primary" id="submit">Nộp bài</button>` : ""}
        ${reviewing() ? `<a class="btn primary" href="#/result">Kết quả</a>` : ""}
        ${S.mode === "study" ? `<button class="btn" id="finish">Kết thúc</button>` : ""}
      </div>
      <div class="quiz">
        <section class="card" id="qcard">
          <div class="badges">
            <span class="badge acc">Câu ${S.idx + 1}/${S.ids.length}</span>
            <span class="badge">Q${q.id}</span>
            <span class="badge">D${q.domain}: ${DOMAIN_SHORT[q.domain]}</span>
            <span class="badge">${TYPES[q.type]}</span>
            ${q.case ? `<button class="badge acc" data-case="${q.case}">📄 Case: ${q.case}</button>` : ""}
            ${stat(q.id) && !reviewing() ? `<span class="badge">Đã làm ${stat(q.id).n} lần, đúng ${stat(q.id).c}</span>` : ""}
          </div>
          ${q.case ? `<p class="small muted">Câu này thuộc case study ${q.case}. <a href="#" data-case="${q.case}">Đọc case study</a>.</p>` : ""}
          <div class="stem">${blocks(q.stem)}</div>
          ${ix ? ixHtml(q, a, key) : auto ? `
            ${multi ? `<p class="small muted">Chọn ${needCount(q)} đáp án.</p>` : ""}
            <div class="opts">${q.options.map((o) => `<button class="opt ${optCls(o)}" data-k="${o.key}" ${key ? "disabled" : ""}><span class="k">${o.key}</span><span>${linkify(o.text)}</span></button>`).join("")}</div>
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
            <button class="btn" id="prev" ${S.idx ? "" : "disabled"}>← Trước</button>
            <button class="btn ${key || exam ? "primary" : ""}" id="next">${S.idx < S.ids.length - 1 ? "Tiếp →" : S.mode === "study" ? "Xong" : reviewing() ? "Kết quả" : "Nộp bài"}</button>
          </div>
          ${key ? revealHtml(q, a, r) : ""}
        </section>
        <aside class="card palette">
          <div class="row small" style="margin-bottom:8px"><b>Danh sách câu</b><span class="spacer"></span><span class="muted tnum" id="palInfo"></span></div>
          <div class="pal-grid">${S.ids.map((x, i) => `<button class="${palClass(x)} ${i === S.idx ? "cur" : ""}" data-i="${i}" title="Q${x}">${i + 1}</button>`).join("")}</div>
          <div class="legend">${exam && !S.submitted
            ? `<span><i style="background:var(--accent-soft);border-color:var(--accent)"></i>Đã trả lời</span><span><i style="background:var(--warn)"></i>Gắn cờ</span>`
            : `<span><i style="background:var(--ok-soft);border-color:var(--ok)"></i>Đúng</span><span><i style="background:var(--bad-soft);border-color:var(--bad)"></i>Sai</span>`}</div>
          <div class="kbd">${ix ? (q.ix.kind === "drag" || q.ix.kind === "order" ? "Kéo thả, hoặc bấm một lựa chọn rồi bấm vào ô · " : "") : "<kbd>A</kbd>–<kbd>F</kbd> chọn · "}<kbd>Enter</kbd> kiểm tra/tiếp · <kbd>←</kbd><kbd>→</kbd> chuyển câu · <kbd>S</kbd> đánh dấu${exam ? " · <kbd>R</kbd> gắn cờ" : ""}</div>
        </aside>
      </div>`;
    bindQuiz(q, a);
    updPalInfo();
    if (exam && !S.submitted) startTimer();
  }

  function revealHtml(q, a, r) {
    const auto = AUTO.has(q.type);
    let verdict = "";
    if (hasIx(q)) {
      const g = ixGrade(q, a.resp);
      verdict = !answered(q, a) ? `<div class="verdict bad">Bạn chưa trả lời. Đáp án đúng được đánh dấu ở trên.</div>`
        : g.ok ? `<div class="verdict ok">✓ Chính xác</div>` : `<div class="verdict bad">✗ Chưa đúng: ${g.right}/${g.total} ${q.ix.kind === "pick" ? "mục đúng đã chọn" : "ô đúng"}. Xem đáp án đúng ở trên.</div>`;
      return `<div class="reveal">${verdict}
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
      ${verdict}
      ${!auto ? `<div class="key"><div class="label">Đáp án</div>${imgs(q.answer_imgs, "đáp án")}
        ${q.answer_text.length ? `<div class="small muted">Đọc tự động từ hình (có thể sai chính tả, hình là chuẩn):</div><ul>${q.answer_text.map((t) => `<li>${esc(t)}</li>`).join("")}</ul>` : ""}</div>` : ""}
      ${solHtml(q)}
    </div>`;
  }

  function updPalInfo() {
    const el = $("#palInfo"); if (!el) return;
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
    $("#prev").onclick = () => move(-1);
    $("#next").onclick = next;
    $$(".pal-grid button").forEach((b) => (b.onclick = () => { S.idx = +b.dataset.i; saveS(); viewQuiz(); scrollTopCard(); }));
    $("#submit")?.addEventListener("click", () => submit(false));
    $("#finish")?.addEventListener("click", finishStudy);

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
        a.done = true; record(id, ixGrade(q, a.resp).ok); saveS(); viewQuiz(); return;
      }
      if (!a.sel.length) return;
      if (multi && a.sel.length !== needCount(q) && !check.warned) { check.warned = true; toast(`Câu này cần chọn ${needCount(q)} đáp án`); return; }
      check.warned = false;
      a.done = true; record(id, gradeSel(q, a.sel)); saveS(); viewQuiz();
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
      if (S.idx < S.ids.length - 1) return move(1);
      if (S.mode === "study") return finishStudy();
      if (reviewing()) return go("result");
      submit(false);
    }
    // keyboard
    document.onkeydown = (e) => {
      if (!location.hash.startsWith("#/quiz") || e.target.matches("textarea, input, select") || e.metaKey || e.ctrlKey || e.altKey || $("dialog[open]")) return;
      const k = e.key.toUpperCase();
      if (auto && /^[A-H]$/.test(k) && q.options.some((o) => o.key === k)) { e.preventDefault(); return choose(k); }
      if (/^[1-8]$/.test(k) && auto && q.options[+k - 1]) { e.preventDefault(); return choose(q.options[+k - 1].key); }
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
        ${ix.pool.map((p, j) => `<div class="dd-item${!ix.reuse && used.has(p) ? " used" : ""}${ddPick === j ? " picked" : ""}" ${key ? "" : 'draggable="true" tabindex="0"'} data-p="${j}">${esc(p)}</div>`).join("")}
        ${ix.reuse && !key ? '<div class="small muted">Mỗi lựa chọn có thể dùng nhiều lần.</div>' : ""}</div>
      <div class="dd-area"><div class="label">Answer area${ix.kind === "order" ? " (đúng thứ tự)" : ""}</div>
        ${slots.map((s, i) => `<div class="dd-row"><span class="dd-label">${esc(s.label)}</span>
          <div class="dd-slot${resp[i] ? " filled" : ""}${mark(i)}" data-s="${i}" ${resp[i] && !key ? 'draggable="true"' : ""}>${resp[i] ? esc(resp[i]) : '<span class="muted">Kéo vào đây</span>'}</div></div>${fix(i, s.answer)}`).join("")}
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
      el.ondragstart = (e) => { e.dataTransfer.setData("text/plain", "p:" + j); e.dataTransfer.effectAllowed = "move"; };
      el.onclick = () => { if (el.classList.contains("used")) return; ddPick = ddPick === j ? null : j; viewQuiz(); };
      el.onkeydown = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); e.stopPropagation(); el.click(); } };
    });
    $$(".dd-slot").forEach((el) => {
      const i = +el.dataset.s;
      el.ondragstart = (e) => { e.dataTransfer.setData("text/plain", "s:" + i); };
      el.ondragover = (e) => { e.preventDefault(); el.classList.add("over"); };
      el.ondragleave = () => el.classList.remove("over");
      el.ondrop = (e) => {
        e.preventDefault(); el.classList.remove("over");
        const [t, n] = e.dataTransfer.getData("text/plain").split(":");
        if (t === "p") place(+n, i);
        else if (t === "s" && +n !== i) { const tmp = resp[i]; resp[i] = resp[+n]; resp[+n] = tmp ?? null; changed(); }
      };
      el.onclick = () => { if (ddPick !== null) place(ddPick, i); else if (resp[i]) { resp[i] = null; changed(); } };
    });
    // dropping a filled slot back onto the pool clears it
    const pool = $(".dd-pool");
    pool.ondragover = (e) => e.preventDefault();
    pool.ondrop = (e) => { e.preventDefault(); const [t, n] = e.dataTransfer.getData("text/plain").split(":"); if (t === "s") { resp[+n] = null; changed(); } };
  }

  function refreshPal() {
    $$(".pal-grid button").forEach((b, i) => { b.className = palClass(S.ids[i]) + (i === S.idx ? " cur" : ""); });
    updPalInfo();
  }
  function move(d) {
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
    S.submitted = true; S.end = Math.min(Date.now(), S.deadline); S.idx = 0;
    S.ids.forEach((x) => { const q = BY_ID.get(x); if (isAuto(q)) record(x, gradeQ(q, A(x))); });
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
            <a class="btn ghost" href="#/${S.mode}">Phiên mới</a>
          </div>
        </div>
      </div>
      <div class="card"><h3>Theo domain</h3><div class="tbl-wrap"><table>
        <tr><th>Domain</th><th>Số câu</th><th>Đúng</th><th>Sai</th><th>Tỉ lệ</th></tr>
        ${doms.map((x) => `<tr><td>D${x.d}: ${DOMAIN_SHORT[x.d]}</td><td class="tnum">${x.n}</td><td class="tnum">${x.c}</td><td class="tnum">${x.w}${x.p ? ` <span class="muted">(+${x.p} chờ)</span>` : ""}</td>
          <td style="min-width:120px"><div class="bar"><span class="ok" style="width:${pct(x.c, x.n)}%"></span><span class="bad" style="width:${pct(x.w, x.n)}%"></span></div><span class="small tnum">${pct(x.c, x.c + x.w)}%</span></td></tr>`).join("")}
      </table></div></div>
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
        <p class="muted">Ghi chú ngắn bằng tiếng Việt: bảng so sánh, ví dụ tính toán và mẹo thi. Mỗi chủ đề liệt kê các câu hỏi liên quan để học ngay sau khi đọc.</p>
        <div class="kn-grid">${KN.map((t, i) => { const s = topicStat(t); return `<a class="card kn-card" href="#/learn/${t.id}">
          <span class="kn-no">${String(i + 1).padStart(2, "0")}</span><strong>${esc(t.title)}</strong>
          <span class="small muted">${t.toc.length} mục · ${t.qids.length} câu liên quan</span>
          <span class="kn-bar"><i style="width:${pct(s.ok, t.qids.length)}%"></i></span>
          <span class="small muted">Đã làm ${s.seen}/${t.qids.length}${s.wrong ? ` · ${s.wrong} sai` : ""}</span></a>`; }).join("")}</div>`;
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
        </aside>
      </div>
      <details class="card kn-qs"><summary>Danh sách ${t.qids.length} câu liên quan</summary><ul>${t.qids.map((q) => qrow(BY_ID.get(q))).join("")}</ul></details>
      <div class="kn-pager">${prev ? `<a class="btn ghost" href="#/learn/${prev.id}">← ${esc(prev.title)}</a>` : "<span></span>"}${next ? `<a class="btn ghost" href="#/learn/${next.id}">${esc(next.title)} →</a>` : ""}</div>`;
    mountWidgets(app);
    const label = `Chủ đề: ${t.title}`;
    $("#knStudy").onclick = () => studyFrom(t.qids, 0, label);
    if (wrongIn.length) $("#knWrong").onclick = () => studyFrom(wrongIn, 0, `Ôn sai: ${t.title}`);
    $$("a[data-q]").forEach((a) => (a.onclick = (e) => {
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
      if (st.s === "book" && !isBook(q.id)) return false;
      if (kw) {
        if (/^\d+$/.test(kw)) return String(q.id).startsWith(kw);
        return [...q.stem, ...q.options.map((o) => o.text), ...q.explanation, q.sol || ""].filter((x) => typeof x === "string").join(" ").toLowerCase().includes(kw);
      }
      return true;
    });
    app.innerHTML = `
      <h1>Tra cứu câu hỏi</h1>
      <div class="card row">
        <input type="search" id="bkw" placeholder="Từ khóa trong đề, đáp án, giải thích, hoặc số câu" value="${esc(st.kw)}">
        <select id="bd"><option value="0">Mọi domain</option>${[1, 2, 3, 4].map((d) => `<option value="${d}" ${st.d === d ? "selected" : ""}>D${d}: ${DOMAIN_SHORT[d]}</option>`).join("")}</select>
        <select id="bt"><option value="">Mọi loại</option>${Object.entries(TYPES).map(([k, v]) => `<option value="${k}" ${st.t === k ? "selected" : ""}>${v}</option>`).join("")}</select>
        <select id="bs">${[["", "Mọi trạng thái"], ["new", "Chưa làm"], ["w", "Sai lần gần nhất"], ["c", "Đúng lần gần nhất"], ["book", "Đánh dấu ⭐"]].map(([k, v]) => `<option value="${k}" ${st.s === k ? "selected" : ""}>${v}</option>`).join("")}</select>
        <span class="spacer"></span><button class="btn primary" id="bstudy" ${list.length ? "" : "disabled"}>Học ${list.length} câu này</button>
      </div>
      <div class="card"><div class="tbl-wrap"><table>
        <tr><th>Câu</th><th>Nội dung</th><th>Domain</th><th>Loại</th><th>Trạng thái</th></tr>
        ${list.map((q) => { const s = stat(q.id); return `<tr><td><a href="#" data-id="${q.id}">Q${q.id}</a>${isBook(q.id) ? " ⭐" : ""}</td><td class="small">${esc(firstLine(q))}${q.case ? ` <span class="badge">${q.case}</span>` : ""}</td><td class="small">D${q.domain}</td><td class="small">${TYPES[q.type]}</td>
          <td>${!s ? '<span class="muted small">Chưa làm</span>' : s.last === "c" ? '<span class="pill ok">Đúng</span>' : '<span class="pill bad">Sai</span>'}</td></tr>`; }).join("") || `<tr><td colspan="5" class="empty">Không tìm thấy câu nào</td></tr>`}
      </table></div></div>`;
    const re = () => { const f = document.activeElement?.id; viewBrowse(); if (f) { const el = $("#" + f); el?.focus(); if (el?.type === "search") el.setSelectionRange(el.value.length, el.value.length); } };
    $("#bkw").oninput = (e) => { st.kw = e.target.value; clearTimeout(viewBrowse.h); viewBrowse.h = setTimeout(re, 200); };
    $("#bd").onchange = (e) => { st.d = +e.target.value; re(); };
    $("#bt").onchange = (e) => { st.t = e.target.value; re(); };
    $("#bs").onchange = (e) => { st.s = e.target.value; re(); };
    $("#bstudy").onclick = () => studyFrom(list.map((q) => q.id), 0);
    $$("[data-id]").forEach((a) => (a.onclick = (e) => { e.preventDefault(); const ids = list.map((q) => q.id); studyFrom(ids, ids.indexOf(+a.dataset.id)); }));
  }

  route();
})();
