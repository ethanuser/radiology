/* Page logic shared by the main page and the personal page.
   <body data-page="main|personal" data-root="." data-stage="m1" data-start="2035"> */
/* global d3, Charts */
/* global Kit, katex, renderMathInElement */
// site icons, registered before the kit hydrates [data-icon] on DOMContentLoaded (so before the first await below)
const KIT = window.Kit || null;
if (KIT) Object.assign(KIT.ICONS, {
  sigma: '<path d="M18 5H6l6.5 7L6 19h12"/>',
  book: '<path d="M2 4.5h6.5A3.5 3.5 0 0 1 12 8v12a2.6 2.6 0 0 0-2.6-2.6H2zM22 4.5h-6.5A3.5 3.5 0 0 0 12 8v12a2.6 2.6 0 0 1 2.6-2.6H22z"/>',
  arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
  swipe: '<path d="M4 12h16M8 8l-4 4 4 4M16 8l4 4-4 4"/>',
  quote: '<path d="M7 7h4v4c0 3-1.5 5-4 6M15 7h4v4c0 3-1.5 5-4 6"/>',
});
const ICON = (n) => (KIT ? KIT.icon(n) : "");
(async function () {
  const { fmt, css } = Charts;
  const BODY = document.body;
  const ROOTP = BODY.dataset.root || ".";
  const REPORT = `${ROOTP}/report.html`;
  const MATH = { delimiters: [{ left: "\\[", right: "\\]", display: true }, { left: "\\(", right: "\\)", display: false }], throwOnError: false };
  const typeset = (root) => { if (window.renderMathInElement) renderMathInElement(root, MATH); };
  const tex = (s) => (window.katex ? katex.renderToString(s, { throwOnError: false }) : s);
  const F = await (await fetch(`${ROOTP}/data/forecast.json`)).json();
  const years = F.years;
  const yi = (y) => years.indexOf(Math.min(2066, Math.max(2026, y)));
  const SUM = Object.fromEntries(F.summary.map((r) => [r.year, r]));
  const JEV = Object.fromEntries(F.jevons.table.map((r) => [r.year, r]));
  const REG = Object.fromEntries(F.regimes.table.map((r) => [r.regime, r]));
  const X = F.extra;
  const S = F.series;
  F.ratio0_gap = 1 - S.R.p50[0];
  F.n_params = F.params.length;
  // aliases so page text can bind tornado swings and derived figures instead of hard-coding them
  const TOR = Object.fromEntries(F.tornado.map((r) => [r.group, r]));
  F.tor = { ai: TOR["AI capability speed"], util: TOR["Future imaging utilization"], assist: TOR["Assistive-AI time savings"],
    reg: TOR["Regulatory delay"], slots: TOR["Residency slot growth"], r0: TOR["Today's shortage (2026 S/D)"] };
  F.tor_other_max = d3.max(F.tornado.filter((r) => !["AI capability speed", "Future imaging utilization", "Assistive-AI time savings"].includes(r.group)),
    (r) => Math.abs(r.pOver2045_high - r.pOver2045_low));
  F.fte2026 = F.extra.supply.head_2026_p50 / F.series.R.p50[0];
  F.ratio0 = F.market.ratio0;
  F.util = F.params.find((p) => p.name === "util_g0");
  F.slot = F.params.find((p) => p.name === "slot_g");
  F.adj_speed = F.market.adj_speed;
  // limits are in log units: show them as percentage changes in radiologists' work
  const expq = (q, sign) => ({ q10: Math.expm1(sign * q.q10), q50: Math.expm1(sign * q.q50), q90: Math.expm1(sign * q.q90) });
  F.adj_up = expq(F.market.adj_max_up, 1);
  F.adj_down = expq(F.market.adj_max, -1);
  F.adj_down = { q10: -F.adj_down.q10, q50: -F.adj_down.q50, q90: -F.adj_down.q90 };
  F.hour_gain_2045 = 1 / (1 - F.extra.time_saved["2045"].p50) - 1; // earnings per hour at fixed fees per exam
  F.pay45_change = 1 - F.extra.labor.by_year["2045"].pay_p50; // median fall in pay relative to other physicians
  // share of the 2045 oversupply risk that comes from the transformative-AI regime
  F.tai_share_2045 = 1 - F.extra.non_tai.weight * F.extra.non_tai["2045"].p_over / SUM[2045].p_oversupply;
  const H = F.history;
  // how much narrower the 2045 demand range gets if the judgment-call inputs were known exactly
  F.subj_shrink = (F.evidence_attribution.find((r) => r.metric === "D" && r.year === 2045 && r.grade === "Subjective") || {}).shrink;
  F.fee_volume_2045 = X.labor.fees_non_tai["1.0"]["2045"].volume.p50; // daily reads for the same income if fees fall with all time saved
  const ROOT = { F, SUM, JEV, REG, X, H, LAB: X.labor, CL: F.claims };
  const FMT = { pct: fmt.pct, pct1: fmt.pct1, x2: fmt.x2, chg: fmt.chg, mult: fmt.mult, int: (v) => d3.format(",.0f")(v),
    x1: (v) => v.toFixed(1), x0: (v) => v.toFixed(0), r100: (v) => d3.format(",.0f")(Math.round(v / 100) * 100), gr: (v) => fmt.pct(v - 1), pp: (v) => (v * 100).toFixed(1) + " percentage points", pts: (v) => Math.round(v * 100) + " percentage points",
    k: (v) => d3.format(",")(Math.round(v / 1000) * 1000),
    yr: (v) => String(Math.round(v)), str: (v) => String(v) };
  const $ = (s) => document.querySelector(s);
  // the kit fills range tracks on user input; values set from code need the same --fill
  const fillR = (r) => r.style.setProperty("--fill", `${((+r.value - +r.min) / (+r.max - +r.min || 1)) * 100}%`);
  const has = (s) => !!document.querySelector(s);

  // ------------------------------------------------------------------ career stage (optional personalization)
  const stages = F.stages;
  let stage = null;
  function loadStage() {
    if (BODY.dataset.stage) {
      const st = stages.find((s) => s.key === BODY.dataset.stage);
      stage = { ...st, start: +(BODY.dataset.start || st.start) };
      return;
    }
    try { const k = localStorage.getItem("stage"); if (k) stage = stages.find((s) => s.key === k) || null; } catch (e) { stage = null; }
  }
  loadStage();
  // years from the Match to independent practice: PGY-1 + 4 DR years + 1-year fellowship (data-train="5" without fellowship)
  const TRAIN = +(BODY.dataset.train || 6);
  function phaseOf(year) {
    if (!stage) return "";
    const A = stage.start;
    if (year >= A) return year === A ? "starting independent practice" : `${year - A} years into practice`;
    if (year >= A - TRAIN) return TRAIN === 6 ? "in residency or fellowship" : "in residency";
    if (year >= A - TRAIN - 4) return "in medical school";
    return "before medical school";
  }

  // ------------------------------------------------------------------ data binding
  const resolve = (path) => path.split(".").reduce((o, k) => (o == null ? undefined : o[k]), ROOT);
  function bind(root = document) {
    root.querySelectorAll("[data-v]").forEach((el) => {
      const v = resolve(el.dataset.v);
      if (v === undefined || v === null) return;
      const f = FMT[el.dataset.f] || FMT.x2; // unknown format: fall back rather than break the page
      if (el.hasAttribute("data-count") && typeof v === "number") countUp(el, v, f); else el.textContent = f(v);
    });
  }
  function countUp(el, v, f) {
    const io = new IntersectionObserver((ents) => ents.forEach((e) => {
      if (!e.isIntersecting) return;
      io.disconnect();
      const t0 = performance.now();
      const step = (t) => { const k = Math.min(1, (t - t0) / 1100); el.textContent = f(v * d3.easeCubicOut(k)); if (k < 1) requestAnimationFrame(step); };
      requestAnimationFrame(step);
    }));
    io.observe(el);
  }

  // ------------------------------------------------------------------ citations: numbering, pop-overs, back-links
  const refOrder = [];
  const citeOcc = {};
  function cite(root = document) {
    root.querySelectorAll("sup.cite[data-ref]:not([data-done])").forEach((el) => {
      el.dataset.done = "1";
      const keys = el.dataset.ref.split(/[;,\s]+/).filter((k) => F.references[k]);
      el.replaceChildren();
      keys.forEach((k, i) => {
        if (!refOrder.includes(k)) refOrder.push(k);
        const n = refOrder.indexOf(k) + 1;
        citeOcc[n] = (citeOcc[n] || 0) + 1;
        const a = document.createElement("a");
        a.href = "#ref-" + n;
        a.id = `cite-${n}-${citeOcc[n]}`;
        a.className = "citelink";
        a.dataset.key = k;
        a.textContent = n;
        el.appendChild(a);
        if (i < keys.length - 1) el.appendChild(document.createTextNode(","));
      });
    });
    renderRefs();
  }
  function renderRefs() {
    const ol = $("#refList");
    if (!ol) return;
    ol.replaceChildren();
    const letters = "abcdefghijklmnopqrstuvwxyz";
    refOrder.forEach((k, i) => {
      const n = i + 1;
      const li = document.createElement("li");
      li.id = "ref-" + n;
      const body = document.createElement("span");
      body.innerHTML = F.references[k].html; // generated by model/references.py: AMA text with <i> and <a> only
      li.appendChild(body);
      // only places still on the page (diagram details and filtered tables re-render their citations)
      const live = [];
      for (let j = 1; j <= (citeOcc[n] || 0); j++) if (document.getElementById(`cite-${n}-${j}`)) live.push(j);
      if (live.length) {
        const back = document.createElement("span");
        back.className = "backlinks";
        back.appendChild(document.createTextNode(" Cited at: "));
        live.forEach((j, m) => {
          const tag = live.length > 1 ? (letters[m] || String(m + 1)) : "";
          const a = document.createElement("a");
          a.href = `#cite-${n}-${j}`;
          a.textContent = "↩" + tag;
          a.title = "Back to where this is cited" + (tag ? ` (${tag})` : "");
          back.appendChild(a);
          back.appendChild(document.createTextNode(" "));
        });
        li.appendChild(back);
      }
      ol.appendChild(li);
    });
  }
  // ------------------------------------------------------------------ pop-over: one card for terms, methods and citations
  // Hover (after a short wait) or focus shows it; a tap or click pins it until you click elsewhere or press Escape.
  // Terms (#term-x) and methods (#m-x) come from the hidden #peeks store, already filled with numbers and typeset math.
  const TRIGGER = 'a.citelink, a[href^="#term-"], a.mlink';
  const pop = document.createElement("div");
  pop.id = "citePop";
  pop.className = "peek citepop";
  pop.setAttribute("role", "dialog");
  pop.hidden = true;
  document.body.appendChild(pop);
  let popPinned = false, popHideTimer = 0, popShowTimer = 0, popFor = null;
  // cards opened from inside a card stack up, so the newer card can offer a way back
  let popStack = [], popTitle = "";
  const mk = (href, html, ext) => { const x = document.createElement("a"); x.href = href; x.innerHTML = html; if (ext) { x.target = "_blank"; x.rel = "noopener"; } return x; };
  function head(icon, text) {
    const h = document.createElement("div");
    h.className = "cp-head";
    h.innerHTML = ICON(icon);
    h.append(text);
    return h;
  }
  function fillCite(a) {
    const k = a.dataset.key, r = F.references[k], n = refOrder.indexOf(k) + 1;
    const ref = document.createElement("div");
    ref.className = "cp-ref";
    ref.innerHTML = r.html; // trusted, generated by model/references.py
    pop.append(head("quote", `Source ${n}`), ref);
    popTitle = `Source ${n}`;
    if (r.use) {
      const u = document.createElement("div");
      u.className = "cp-use";
      const b = document.createElement("b");
      b.textContent = "Supports: ";
      u.append(b, document.createTextNode(r.use));
      pop.appendChild(u);
    }
    const acts = document.createElement("div");
    acts.className = "cp-acts";
    acts.appendChild(mk(r.passage || r.href, `${r.passage ? "Open at this passage" : "Open source"} ${ICON("external")}`, true));
    acts.appendChild(mk(`${REPORT}#references`, `All references ${ICON("book")}`));
    pop.appendChild(acts);
    pop.setAttribute("aria-label", `Source ${n}`);
  }
  function fillStored(a, kind) {
    const key = a.getAttribute("href").slice(1);
    const src = document.querySelector(`#peeks [data-peek="${key}"]`);
    if (!src) return false;
    const body = src.cloneNode(true);
    body.removeAttribute("data-peek");
    body.querySelectorAll("[id]").forEach((n) => n.removeAttribute("id"));
    body.querySelectorAll("a.citelink").forEach((c) => c.removeAttribute("id")); // keep cite ids unique on the page
    pop.append(head(kind === "m" ? "sigma" : "info", kind === "m" ? "How we model it" : "Definition"), ...body.childNodes);
    if (src.dataset.report) {
      const acts = document.createElement("div");
      acts.className = "cp-acts";
      acts.appendChild(mk(`${REPORT}#${src.dataset.report}`, `${src.dataset.reportLabel || "Full method in the report"} ${ICON("arrow")}`));
      pop.appendChild(acts);
    }
    popTitle = (src.querySelector("h4") || src).textContent.trim().slice(0, 60);
    pop.setAttribute("aria-label", popTitle);
    return true;
  }
  function showPop(a, pin, goingBack = false) {
    clearTimeout(popShowTimer); clearTimeout(popHideTimer);
    if (popFor === a && !pop.hidden) { popPinned = popPinned || !!pin; return; }
    // a link inside the open card swaps the card in place and remembers the one it replaced
    const inside = goingBack || (!pop.hidden && pop.contains(a));
    const keepAt = inside ? { left: pop.style.left, top: pop.style.top } : null;
    const prev = { a: popFor, title: popTitle };
    const href = a.getAttribute("href") || "";
    const render = () => (a.classList.contains("citelink") ? (fillCite(a), true) : fillStored(a, href.startsWith("#m-") ? "m" : "t"));
    pop.replaceChildren();
    if (!render()) return;
    if (!inside) popStack = [];
    else if (!goingBack && prev.a) popStack.push(prev);
    if (popStack.length) {
      const top = popStack[popStack.length - 1];
      const back = document.createElement("button");
      back.type = "button"; back.className = "icon-btn sm cp-back";
      back.setAttribute("aria-label", `Back to ${top.title}`);
      back.dataset.tip = `Back to ${top.title}`;
      back.innerHTML = ICON("back");
      back.addEventListener("click", (e) => { e.stopPropagation(); const p = popStack.pop(); if (p) showPop(p.a, true, true); });
      pop.querySelector(".cp-head").prepend(back);
    }
    pop.hidden = false;
    popFor = a;
    pop.style.animation = "none"; void pop.offsetWidth; pop.style.animation = "";
    const rc = a.getBoundingClientRect();
    const w = Math.min(400, window.innerWidth - 24);
    pop.style.width = w + "px";
    pop.style.left = Math.min(window.innerWidth - w - 12, Math.max(12, rc.left + rc.width / 2 - w / 2)) + "px";
    pop.style.top = rc.bottom + 8 + "px";
    const ph = pop.offsetHeight;
    if (rc.bottom + 8 + ph > window.innerHeight - 8) pop.style.top = Math.max(8, rc.top - ph - 8) + "px";
    if (keepAt) { pop.style.left = keepAt.left; pop.style.top = Math.min(parseFloat(keepAt.top), window.innerHeight - ph - 8) + "px"; }
    popPinned = !!pin || inside;
    if (!inside) a.setAttribute("aria-expanded", "true");
  }
  function hidePop() {
    clearTimeout(popShowTimer);
    if (pop.hidden) return;
    pop.hidden = true; popPinned = false; popStack = [];
    if (popFor) popFor.setAttribute("aria-expanded", "false");
    popFor = null;
  }
  const trig = (n) => n && n.closest && n.closest(TRIGGER);
  document.addEventListener("pointerover", (ev) => {
    const a = trig(ev.target);
    // links inside a card open their own card on click, not on hover, so moving across a card never replaces it
    if (!a || ev.pointerType === "touch" || popPinned || pop.contains(a)) return;
    clearTimeout(popHideTimer); clearTimeout(popShowTimer);
    // a short wait for terms, so reading across a sentence doesn't flash cards; none once a card is open
    const wait = a.classList.contains("citelink") || !pop.hidden ? 0 : 220;
    popShowTimer = setTimeout(() => showPop(a, false), wait);
  });
  document.addEventListener("pointerout", (ev) => {
    const a = trig(ev.target);
    if (!a || popPinned || pop.contains(a)) return;
    clearTimeout(popShowTimer);
    popHideTimer = setTimeout(() => { if (!pop.matches(":hover")) hidePop(); }, 280);
  });
  pop.addEventListener("pointerleave", () => { if (!popPinned) popHideTimer = setTimeout(hidePop, 250); });
  pop.addEventListener("pointerenter", () => clearTimeout(popHideTimer));
  document.addEventListener("focusin", (ev) => { const a = trig(ev.target); if (a && !pop.contains(a) && a.matches(":focus-visible")) showPop(a, false); });
  document.addEventListener("click", (ev) => {
    const a = trig(ev.target);
    if (a) { ev.preventDefault(); ev.stopPropagation(); showPop(a, true); return; }
    if (!pop.hidden && !pop.contains(ev.target)) hidePop();
    if (pop.contains(ev.target) && ev.target.closest('a[href^="#"]')) setTimeout(hidePop, 0);
  }, true);
  document.addEventListener("keydown", (ev) => { if (ev.key === "Escape") hidePop(); });
  window.addEventListener("scroll", () => { if (!pop.hidden && !popPinned) hidePop(); }, { passive: true });
  // links that arrive with #term-… or #m-… (old bookmarks, the personal page) open the card instead of jumping to nothing
  function openFromHash() {
    const h = location.hash;
    if (!/^#(term|m)-/.test(h) || !document.querySelector(`#peeks [data-peek="${h.slice(1)}"]`)) return;
    const a = document.createElement("a");
    a.href = h; a.className = "sr-only"; a.style.position = "fixed"; a.style.top = "35vh"; a.style.left = "50%";
    document.body.appendChild(a);
    showPop(a, true);
  }

  bind();
  cite();
  typeset(document.body);
  openFromHash();

  // ------------------------------------------------------------------ helpers
  const col = () => ({ d: css("--c1"), s: css("--c2"), r: css("--c7"), a: css("--c3"), y: css("--c4"), m: css("--c5"), g: css("--c6"), red: css("--c8") });
  const youMark = () => (stage ? { x: Math.min(2066, stage.start), label: `you start practice (${stage.start})` } : null);

  // ------------------------------------------------------------------ hero
  function heroChart() {
    if (!has("#heroChart")) return;
    const c = col();
    Charts.fan("#heroChart", { years, height: 310, animate: true, mark: youMark(), bands: [[10, 90]],
      series: [{ label: "Demand", color: c.d, q: S.D }, { label: "Supply", color: c.s, q: S.Sd }], yLabel: "Radiologist FTEs (2026 demand = 1)",
      extraLines: [{ values: S.B.p50, color: c.d, opacity: 0.8, width: 1.4, dash: "4 4", label: "Demand without new AI (median)", endLabel: "demand without new AI" }] });
  }

  // ------------------------------------------------------------------ stage selector & stage-dependent text
  function stageSummary() {
    if (!stage) return "Pick a stage to mark your own timeline on the charts and in the year-by-year story.";
    const A = stage.start, p = (y) => fmt.pct(F.probs.p_oversupply[yi(y)]);
    return `You would start practice around ${A}. Chance of meaningful oversupply then: ${p(A)}; 10 years in: ${p(A + 10)}; ` +
      `20 years in: ${p(A + 20)}. Chance of a meaningful shortage then: ${fmt.pct(F.probs.p_shortage_10[yi(A)])}.`;
  }
  function stageUI() {
    const out = $("#stageSummary");
    if (out) out.textContent = stageSummary();
    document.querySelectorAll(".stage-note").forEach((el) => {
      const y = +el.dataset.year;
      el.hidden = !stage;
      if (stage) el.innerHTML = `${ICON("user")}<span>In ${y} you would be ${phaseOf(y)}.</span>`;
    });
  }

  // ------------------------------------------------------------------ scrollytelling dashboard
  let dash = null, curYear = 2026, curTag = "";
  function dashChart() {
    if (!has("#dashChart")) return;
    const c = col();
    dash = Charts.fan("#dashChart", { years, height: 230, reveal: curYear, endLabels: false, yDomain: [0.55, 1.85], bands: [[10, 90]],
      series: [{ label: "Demand", color: c.d, q: S.D }, { label: "Supply", color: c.s, q: S.Sd }], refs: [{ y: 1 }], mark: youMark(), yLabel: "FTEs (2026 demand = 1)" });
  }
  function careerTrack() {
    const tr = $("#careerTrack");
    if (!tr) return;
    tr.replaceChildren();
    const x = (y) => ((Math.min(2066, Math.max(2026, y)) - 2026) / 40) * 100 + "%";
    if (stage) {
      const A = stage.start;
      [[A - TRAIN - 4, A - TRAIN, "--axis"], [A - TRAIN, A, "--c4"], [A, 2066, "--c1"]].forEach(([a, b, cc]) => {
        if (b <= 2026) return;
        const d = document.createElement("div");
        d.className = "bar"; d.style.left = x(a); d.style.width = `calc(${x(b)} - ${x(a)} - 2px)`; d.style.background = `var(${cc})`;
        tr.appendChild(d);
      });
      [[A - TRAIN, "Residency"], [A, "Practice"], [A + 10, "+10"], [A + 20, "+20"], [A + 30, "+30"]].forEach(([y, t]) => {
        if (y < 2026 || y > 2066) return;
        const l = document.createElement("div"); l.className = "lbl"; l.style.left = x(y); l.textContent = t; tr.appendChild(l);
      });
    } else {
      const d = document.createElement("div"); d.className = "bar"; d.style.left = "0"; d.style.width = "100%"; d.style.background = "var(--grid)"; tr.appendChild(d);
      [2026, 2036, 2046, 2056, 2066].forEach((y) => { const l = document.createElement("div"); l.className = "lbl"; l.style.left = x(y); l.textContent = y; tr.appendChild(l); });
    }
    const now = document.createElement("div"); now.className = "now"; now.id = "careerNow"; now.style.left = x(curYear); tr.appendChild(now);
  }
  function setYear(y, tag) {
    if (!has("#dYear")) return;
    curYear = y; curTag = tag;
    const i = yi(y);
    const q = (k) => [S[k].p10[i], S[k].p50[i], S[k].p90[i]];
    $("#dYear").textContent = y;
    $("#dTag").textContent = stage ? `${tag}, you: ${phaseOf(y)}` : tag;
    const [r10, r50, r90] = q("R");
    $("#dRatio").textContent = fmt.x2(r50);
    $("#dRatioR").textContent = `80% range: ${fmt.x2(r10)}–${fmt.x2(r90)}`;
    const po = F.probs.p_oversupply[i];
    $("#dOver").textContent = fmt.pct(po);
    $("#dOverM").style.width = Math.min(100, po * 100) + "%";
    const [t10, t50, t90] = q("time_saved");
    $("#dSaved").textContent = fmt.pct(t50);
    $("#dSavedR").textContent = `80% range: ${fmt.pct(t10)}–${fmt.pct(t90)}`;
    const [d10, d50, d90] = q("D");
    $("#dDem").textContent = fmt.x2(d50);
    $("#dDemR").textContent = `80% range: ${fmt.x2(d10)}–${fmt.x2(d90)}`;
    const [a10, a50, a90] = q("auto");
    $("#dAuto").textContent = fmt.pct(a50);
    $("#dAutoR").textContent = `80% range: ${fmt.pct(a10)}–${fmt.pct(a90)}`;
    if (has("#dBelow")) $("#dBelow").textContent = y === 2026 ? "–" : fmt.pct(F.probs.p_work_below_today_pre[i]);
    const now = $("#careerNow");
    if (now) now.style.left = ((y - 2026) / 40) * 100 + "%";
    if (dash) dash.setReveal(Math.max(2026.6, y));
  }
  const chapters = [...document.querySelectorAll(".chapter")];
  if (chapters.length) {
    curTag = chapters[0].dataset.tag;
    const io = new IntersectionObserver((ents) => ents.forEach((e) => {
      if (e.isIntersecting) { chapters.forEach((c) => c.classList.toggle("on", c === e.target)); setYear(+e.target.dataset.year, e.target.dataset.tag); }
    }), { rootMargin: "-45% 0px -45% 0px" });
    chapters.forEach((c) => io.observe(c));
    chapters[0].classList.add("on");
  }

  // ------------------------------------------------------------------ charts
  function historyChart() {
    if (has("#historyChart")) Charts.history("#historyChart", H);
  }
  function probChart() {
    if (!has("#probChart")) return;
    const c = col();
    Charts.lines("#probChart", { years, height: 320, yDomain: [0, 0.6], mark: youMark(), legend: true, yLabel: "Share of simulated futures",
      series: [
        { label: "Workload below 2026 level (before market adjustment)", color: c.d, values: F.probs.p_work_below_today_pre },
        { label: "Meaningful oversupply (ratio above 1.10)", color: c.s, values: F.probs.p_oversupply },
        { label: "Demand below 80% of 2026", color: c.a, values: F.probs.p_demand_below_80 },
        { label: "Demand below 50% of 2026", color: c.y, values: F.probs.p_demand_below_50 }] });
  }
  function compChart() {
    if (!has("#compChart")) return;
    const c = col();
    const keys = ["interp", "draft", "consult", "admin", "proc", "oversight", "newtasks"];
    const colors = [c.d, c.s, c.a, c.y, c.m, c.g, c.r];
    Charts.stacked("#compChart", { years, height: 360, yDomain: [0, 1], yFmt: d3.format(".0%"), valueFmt: d3.format(".0%"), yLabel: "Share of working time (mean)",
      layers: keys.map((k, i) => ({ label: F.composition_labels[k], values: F.composition[k], color: colors[i] })) });
  }

  function predictionTable() {
    const t = $("#predictionTable");
    if (!t || !X.predictions) return;
    t.innerHTML = `<thead><tr><th>Check</th><th>Event</th><th class="num">Model's forecast</th></tr></thead><tbody>` +
      X.predictions.map((p) => `<tr><td>${p.check}</td><td>${p.event}<div class="muted small">Checked against: ${p.resolution}</div></td><td class="num">${p.p !== undefined ? fmt.pct(p.p) + " chance"
        : `${d3.format(",.0f")(p.p50)} (80% range ${d3.format(",.0f")(p.p10)}–${d3.format(",.0f")(p.p90)})`}</td></tr>`).join("") + "</tbody>";
  }

  // ------------------------------------------------------------------ careers
  function careerTable() {
    const t = $("#stageTable");
    if (!t) return;
    const two = (r, k) => `${fmt.pct(r[k + "_nt"])} / ${fmt.pct(r[k])}`;
    // grouped header: one "chance of meaningful oversupply" label over short year columns keeps every column as narrow as its numbers
    t.innerHTML = `<thead><tr><th rowspan="2" class="lab">Where you are in fall 2026</th><th rowspan="2" class="num">Start of practice*</th>
      <th colspan="4" class="grp">Chance of a surplus over 10% (stall to fast AI / all futures)</th><th rowspan="2" class="num">Shortage at start</th></tr>
      <tr><th class="num">At start</th><th class="num">10 years in</th><th class="num">20 years in</th><th class="num">Any year to 2066</th></tr></thead><tbody>` +
      X.stages.map((r) => `<tr class="${stage && stage.key === r.key ? "hl" : ""}"><td class="lab">${r.label}</td><td class="num">${r.key === "attending" ? "now" : r.start}</td>
      <td class="num">${two(r, "entry_p_over")}</td><td class="num">${two(r, "y10_p_over")}</td><td class="num">${two(r, "y20_p_over")}</td>
      <td class="num">${two(r, "p_any_over_career")}</td><td class="num">${two(r, "entry_p_short10")}</td></tr>`).join("") + "</tbody>";
  }
  function horizon() {
    const el = $("#horizon");
    if (!el) return;
    const A = stage ? stage.start : 2035;
    const cards = [[A, stage ? "When you start practice" : "Mid-2030s entry"], [A + 10, "10 years later"], [A + 20, "20 years later"],
      [Math.min(A + 30, 2066), A + 30 > 2066 ? `End of forecast (${2066 - A} years in)` : "30 years later"]];
    el.innerHTML = cards.map(([y, t]) => {
      const i = yi(y);
      return `<div class="hcard"><div class="y">${Math.min(y, 2066)}</div><div class="t">${t}</div><div class="big">${fmt.pct(F.probs.p_oversupply[i])}</div>
      <div class="cap">chance of <a href="#term-oversupply">meaningful oversupply</a></div>
      <ul><li>Supply/demand ratio: <b>${fmt.x2(S.R.p50[i])}</b></li><li>FTE demand: <b>${fmt.x2(S.D.p50[i])}</b> (80% range ${fmt.x2(S.D.p10[i])}–${fmt.x2(S.D.p90[i])})</li>
      <li>AI time saved: <b>${fmt.pct(S.time_saved.p50[i])}</b></li><li>P(workload below today, before market adjustment): <b>${fmt.pct(F.probs.p_work_below_today_pre[i])}</b></li></ul></div>`;
    }).join("");
  }
  function signposts() {
    const t = $("#signpostTable");
    if (!t) return;
    t.innerHTML = `<thead><tr><th rowspan="2" class="lab">If we observe</th><th colspan="3" class="grp">Chance of meaningful oversupply</th></tr>
      <tr><th class="num">2035</th><th class="num">2045</th><th class="num">2055</th></tr></thead><tbody>` +
      X.signposts.filter((r) => !/†|regime|branch/i.test(r.label)).map((r) => `<tr><td>${r.label}<div class="muted small">${fmt.pct(r.share)} of simulated futures</div></td><td class="num">${fmt.pct(r.p_over_2035)}</td><td class="num">${fmt.pct(r.p_over_2045)}</td><td class="num">${fmt.pct(r.p_over_2055)}</td></tr>`).join("") + "</tbody>";
  }

  // ------------------------------------------------------------------ explorer
  let SAM = null;
  const filt = { regime: "any", reg_lag: "any", util_g0: "any", new_max: "any", slot_g: "any" };
  const baseW = F.regimes.weights.slice();
  let userW = baseW.slice();
  const terc = {};
  async function loadSamples() {
    if (SAM) return;
    SAM = await (await fetch(`${ROOTP}/data/samples.json`)).json();
    ["reg_lag", "util_g0", "new_max", "slot_g"].forEach((k) => { const v = SAM.inputs[k].slice().sort((a, b) => a - b); terc[k] = [v[Math.floor(v.length / 3)], v[Math.floor((2 * v.length) / 3)]]; });
    const cnt = [0, 0, 0, 0]; SAM.inputs.regime.forEach((r) => cnt[r]++);
    SAM.freq = cnt.map((c) => c / SAM.n);
    explorerRender();
  }
  function weightsUI() {
    const el = $("#weights");
    if (!el) return;
    el.replaceChildren();
    F.regimes.names.forEach((n, r) => {
      const row = document.createElement("label"); row.className = "wslider";
      const a = document.createElement("span"); a.textContent = n;
      const inp = document.createElement("input"); inp.type = "range"; inp.min = 0; inp.max = 100; inp.value = Math.round(userW[r] * 100); inp.setAttribute("aria-label", n + " weight");
      const v = document.createElement("span"); v.className = "wval"; v.textContent = inp.value + "%";
      inp.addEventListener("input", () => { userW[r] = +inp.value / 100; v.textContent = inp.value + "%"; explorerRender(); });
      row.append(a, inp, v); el.appendChild(row); fillR(inp);
    });
  }
  if (has("#resetW")) $("#resetW").addEventListener("click", (e) => {
    userW = baseW.slice(); weightsUI(); explorerRender();
    if (KIT) { KIT.replay(e.currentTarget.querySelector("svg"), "press"); KIT.toast("Regime weights reset to the forecast's", "info"); }
  });
  document.querySelectorAll("#filters .seg[data-filter]").forEach((seg) => seg.addEventListener("change", (e) => { filt[seg.dataset.filter] = e.detail; explorerRender(); }));
  function wq(vals, w, q) {
    const idx = vals.map((v, i) => i).sort((a, b) => vals[a] - vals[b]);
    const tot = w.reduce((s, x) => s + x, 0);
    let c = 0;
    for (const i of idx) { c += w[i]; if (c >= q * tot) return vals[i]; }
    return vals[idx[idx.length - 1]];
  }
  function explorerRender() {
    if (!SAM || !has("#exChart")) return;
    const n = SAM.n, I = SAM.inputs, keep = [], w = [];
    for (let i = 0; i < n; i++) {
      if (filt.regime !== "any" && I.regime[i] !== +filt.regime) continue;
      let ok = true;
      for (const k of ["reg_lag", "util_g0", "new_max", "slot_g"]) {
        if (filt[k] === "any") continue;
        const v = I[k][i], [a, b] = terc[k];
        if ((v < a ? "lo" : v < b ? "mid" : "hi") !== filt[k]) { ok = false; break; }
      }
      if (!ok) continue;
      keep.push(i);
      w.push(filt.regime === "any" ? userW[I.regime[i]] / SAM.freq[I.regime[i]] : 1);
    }
    const mc = $("#matchCount");
    mc.innerHTML = keep.length < 30 ? `<b>${keep.length}</b> of ${n} futures match. Too few for stable estimates; relax a filter.`
      : `<b>${keep.length}</b> of ${n} sampled futures match${filt.regime === "any" ? ", weighted by your regime weights" : ""}.`;
    if (keep.length < 5) return;
    const qs = (key) => {
      const out = { p10: [], p25: [], p50: [], p75: [], p90: [] };
      SAM.outputs[key].forEach((arr) => { const vals = keep.map((i) => arr[i] / 1000); [10, 25, 50, 75, 90].forEach((q) => out["p" + q].push(wq(vals, w, q / 100))); });
      return out;
    };
    const D = qs("D"), Sq = qs("Sd"), R = qs("R");
    const prob = (key, yr, test) => { const j = SAM.years.indexOf(yr); let s = 0, t = 0; keep.forEach((i, k) => { t += w[k]; if (test(SAM.outputs[key][j][i] / 1000)) s += w[k]; }); return s / t; };
    const te = $("#exTiles");
    te.replaceChildren();
    [["Oversupply 2035", fmt.pct(prob("R", 2035, (v) => v > 1.1))], ["Oversupply 2045", fmt.pct(prob("R", 2045, (v) => v > 1.1))],
      ["Oversupply 2055", fmt.pct(prob("R", 2055, (v) => v > 1.1))], ["Median FTE demand 2045", fmt.x2(D.p50[yi(2045)])]].forEach(([l, v]) => {
      const d = document.createElement("div"); d.className = "tile";
      const a = document.createElement("div"); a.className = "label"; a.textContent = l;
      const b = document.createElement("div"); b.className = "value"; b.textContent = v;
      d.append(a, b); te.appendChild(d);
    });
    const c = col();
    const pick = keep.filter((_, k) => k % Math.max(1, Math.floor(keep.length / 24)) === 0).slice(0, 24);
    Charts.fan("#exChart", { years, height: 340, yDomain: [0.3, 2.0], mark: youMark(), bands: [[10, 90]], refs: [{ y: 1 }], yLabel: "Radiologist FTEs (2026 demand = 1)",
      series: [{ label: "Demand", color: c.d, q: D }, { label: "Supply", color: c.s, q: Sq }],
      extraLines: pick.map((i) => ({ values: SAM.outputs.D.map((arr) => arr[i] / 1000), color: c.d, opacity: 0.28, width: 0.9 })) });
    Charts.fan("#exRatio", { years, height: 260, yDomain: [0.5, 2.0], bands: [[10, 90], [25, 75]], yLabel: "Supply/demand ratio",
      series: [{ label: "Supply/demand", color: c.r, q: R }], refs: [{ y: 1, color: css("--ink-2"), label: "balance" }, { y: 1.1, color: c.red, label: "oversupply" }] });
  }
  if (has("#explore")) {
    const exIO = new IntersectionObserver((e) => { if (e.some((x) => x.isIntersecting)) { exIO.disconnect(); loadSamples(); } }, { rootMargin: "400px" });
    exIO.observe($("#explore"));
    weightsUI();
  }

  // ------------------------------------------------------------------ render all + theme/resize
  function renderAll() {
    stageUI();
    heroChart(); dashChart(); careerTrack(); setYear(curYear, curTag);
    historyChart(); probChart(); compChart(); careerTable(); horizon(); explorerRender(); predictionTable();
  }
  signposts();
  renderAll();
  cite();

  // the main page's own pieces (read.js) share the data, bindings and career stage loaded here
  window.R66 = { F, SUM, X, years, fmt, css, reduced: window.matchMedia("(prefers-reduced-motion: reduce)").matches, stages, yi,
    get stage() { return stage; },
    set stage(v) {
      stage = v;
      try { if (v) localStorage.setItem("stage", v.key); else localStorage.removeItem("stage"); } catch (e) { /* storage unavailable */ }
      careerTable();
    } };
  window.dispatchEvent(new Event("r66"));

  // charts read colors from CSS, so redraw them once the kit has switched light and dark (it sets html[data-mode])
  new MutationObserver(() => renderAll()).observe(document.documentElement, { attributes: true, attributeFilter: ["data-mode"] });
  let rw = 0, lastW = window.innerWidth;
  window.addEventListener("resize", () => { if (Math.abs(window.innerWidth - lastW) < 40) return; lastW = window.innerWidth; clearTimeout(rw); rw = setTimeout(renderAll, 200); });
  const prog = $("#progress");
  const navs = [...document.querySelectorAll(".navlinks a[href^='#']")];
  const secs = navs.map((a) => document.querySelector(a.getAttribute("href")));
  window.addEventListener("scroll", () => {
    const h = document.documentElement;
    if (prog) prog.style.width = (h.scrollTop / (h.scrollHeight - h.clientHeight)) * 100 + "%";
    let act = -1;
    secs.forEach((s, i) => { if (s && s.getBoundingClientRect().top < 120) act = i; });
    navs.forEach((a, i) => a.classList.toggle("active", i === act));
  }, { passive: true });
})();
