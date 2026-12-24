/* Main page only: the "Your read" panel and the findings' charts.
   Data and shared pieces come from app.js through window.R66; panel numbers come from data/grid.json, counted by the model
   (model/export_web.py, grid_json) over every simulated future that matches a setting. */
/* global d3, Charts, Kit */
(function () {
  const start = async () => {
    const { F, SUM, X, years, fmt, css, reduced, stages } = window.R66;
    const $ = (s) => document.querySelector(s);
    const G = await (await fetch("data/grid.json")).json();
    const CL = F.claims;
    const pct = (v) => fmt.pct(v);
    const svgText = (g, x, y, t, cls = "lbl-ink2", anchor = "start") => g.append("text").attr("x", x).attr("y", y).attr("text-anchor", anchor).attr("class", cls).text(t);
    const tipOn = (sel, title, rows) => sel.on("pointermove pointerdown", (ev) => Charts.tipShow(ev, title, rows)).on("pointerleave", Charts.tipHide);
    const caption = (B, y, t) => svgText(B.g, B.W < 520 ? -B.m.l : 0, y, t);
    const box = (el, height, m) => {
      const n = $(el); n.replaceChildren(); n.classList.add("chart");
      const W = Math.max(280, n.clientWidth), svg = d3.select(n).append("svg").attr("viewBox", `0 0 ${W} ${height}`);
      return { n, W, m, w: W - m.l - m.r, h: height - m.t - m.b, svg, g: svg.append("g").attr("transform", `translate(${m.l},${m.t})`) };
    };
    // three outcomes, one color each, everywhere on the page: blue = too few radiologists, orange = too many
    const OUT = [["short", "Shortage over 10%", "--c1"], ["mid", "Within 10% of balance", "--mid"], ["over", "Surplus over 10%", "--c2"]];
    const segOn = (id, fn) => { const s = $(id); if (s) s.addEventListener("change", (e) => { if (e.detail != null) fn(typeof e.detail === "object" ? e.detail.value : e.detail); }); };
    const segSet = (id, v) => { const s = $(id); s.querySelectorAll("button").forEach((b) => b.setAttribute("aria-checked", String(b.dataset.value === String(v)))); if (window.Kit && Kit.initSegments) Kit.initSegments(s.parentElement); };

    // ---------------------------------------------------------------- state, kept in the address so a read can be shared
    const q = new URLSearchParams(location.search);
    const pick = (k, max) => { const v = parseInt(q.get(k), 10); return v >= 0 && v <= max ? v : 0; };
    const st = { ai: pick("ai", 4), img: pick("img", 3), ret: pick("ret", 2), y: Math.min(2066, Math.max(2026, parseInt(q.get("y"), 10) || 2045)) };
    const isMain = () => !st.ai && !st.img && !st.ret;
    const cell = () => G.cells[st.ai][st.img][st.ret];
    const at = (c, y) => { const i = y - 2026, over = c.over[i] / 1000, short = c.short[i] / 1000; return { over, short, mid: 1 - over - short, r: c.mid[i] / 1000, lo: c.lo[i] / 1000, hi: c.hi[i] / 1000 }; };
    const link = () => { const p = new URLSearchParams(); Object.entries({ ai: st.ai, img: st.img, ret: st.ret }).forEach(([k, v]) => v && p.set(k, v)); if (st.y !== 2045) p.set("y", st.y); const s = p.toString(); return location.origin + location.pathname + (s ? "?" + s : "") + "#read"; };

    // ---------------------------------------------------------------- 100 futures
    const waf = $("#waffle");
    for (let i = 0; i < 100; i++) waf.appendChild(document.createElement("i"));
    const cells = [...waf.children];
    function hundred(p) { // whole futures that add to 100 (largest remainders)
      const raw = [p.short * 100, p.mid * 100, p.over * 100], n = raw.map(Math.floor);
      raw.map((v, i) => [v - n[i], i]).sort((a, b) => b[0] - a[0]).slice(0, 100 - d3.sum(n)).forEach(([, i]) => { n[i] += 1; });
      return n;
    }
    const ERA = [[2026, "Too few radiologists today, by about 6%."], [2028, "New graduates still enter a short or balanced market."],
      [2033, "Residency growth and AI drafting have closed most of the gap."], [2039, "AI may read many simple exams first. A surplus now depends mostly on how far general AI has gone."],
      [2050, "Residency programs have had time to react to whatever came."], [2060, "This far out, read the shape, not the number."]];
    function drawYear() {
      const p = at(cell(), st.y), n = hundred(p);
      cells.forEach((c, i) => { c.className = i < n[0] ? "short" : i < n[0] + n[1] ? "mid" : "over"; });
      waf.setAttribute("aria-label", `Of 100 futures in ${st.y}: ${n[0]} with a shortage over 10%, ${n[1]} within 10% of balance, ${n[2]} with a surplus over 10%`);
      $("#wafYear").textContent = st.y;
      $("#counts").innerHTML = OUT.map(([k, t], i) => `<li class="${k}"><b>${n[i]}</b><span>${t}</span></li>`).join("");
      const r = $("#yrRange"); r.value = st.y; r.style.setProperty("--fill", `${((st.y - 2026) / 40) * 100}%`);
      const gap = (v) => (Math.abs(v - 1) < 0.005 ? "in balance" : `${Math.round(Math.abs(v - 1) * 100)}% ${v > 1 ? "more" : "fewer"} radiologists than the work needs`);
      let s = isMain() ? ERA.filter(([y]) => y <= st.y).pop()[1] : `Counted over ${d3.format(",")(cell().n)} matching futures; dashed lines show the full forecast.`;
      s += ` Median: ${gap(p.r)}.`;
      const you = window.R66.stage;
      if (you) {
        const f = (y) => pct(at(cell(), Math.min(2066, y)).over);
        s += ` Starting in ${you.start}, your chance of a surplus is ${f(you.start)} at the start, ${f(you.start + 10)} ten years in and ${f(you.start + 20)} at twenty.`;
      }
      $("#say").textContent = s;
      if (time) time.mark();
    }

    // ---------------------------------------------------------------- the same futures, every year
    let time = null;
    function drawTime() {
      const c = cell(), H = 300, m = { t: 22, r: 12, b: 26, l: 40 }, B = box("#timeChart", H, m);
      const x = d3.scaleLinear([2026, 2066], [0, B.w]), y = d3.scaleLinear([0, 1], [B.h, 0]);
      const over = years.map((yr) => at(c, yr).over), top = years.map((yr) => 1 - at(c, yr).short);
      const area = (lo, hi) => d3.area().x((d, i) => x(years[i])).y0((d, i) => y(lo(i))).y1((d, i) => y(hi(i))).curve(d3.curveMonotoneX)(years);
      const P = (d, cls) => B.g.append("path").attr("d", d).attr("class", cls);
      P(area(() => 0, () => 1), "a-mid"); P(area(() => 0, (i) => over[i]), "a-over"); P(area((i) => top[i], () => 1), "a-short");
      if (!isMain()) { // where the forecast itself puts the two edges
        const b = G.cells[0][0][0], ln = (f) => d3.line().x((d, i) => x(years[i])).y((d, i) => y(f(at(b, years[i])))).curve(d3.curveMonotoneX)(years);
        P(ln((p) => p.over), "ghost"); P(ln((p) => 1 - p.short), "ghost");
      }
      B.g.append("g").attr("class", "axis").attr("transform", `translate(0,${B.h})`).call(d3.axisBottom(x).tickValues([2026, 2035, 2045, 2055, 2066]).tickFormat(d3.format("d")).tickSizeOuter(0));
      B.g.append("g").attr("class", "axis").call(d3.axisLeft(y).tickValues([0, 0.25, 0.5, 0.75, 1]).tickFormat(d3.format(".0%")).tickSize(0)).call((s) => s.select(".domain").remove());
      // name each area where it is thickest across the label's own width; skip it if it fits nowhere (the squares carry the key)
      const name = (t, lo, hi) => {
        const half = t.length * 3.7 + 6; let best = 0, bx = 0, by = 0;
        for (let px = half; px <= B.w - half; px += 8) {
          const a = Math.max(0, Math.floor(x.invert(px - half)) - 2026), z = Math.min(40, Math.ceil(x.invert(px + half)) - 2026);
          let top = 1, bot = 0; for (let i = a; i <= z; i++) { top = Math.min(top, hi(i)); bot = Math.max(bot, lo(i)); }
          const you = window.R66.stage, near = (yr) => Math.abs(px - x(yr)) < half;
          const off = near(st.y) || (you && near(you.start)) ? 0.5 : 1; // keep clear of the year and start lines
          if ((top - bot) * off > best) { best = (top - bot) * off; bx = px; by = y((top + bot) / 2); }
        }
        if (best * B.h > 17) svgText(B.g, bx, by + 4, t, "a-lab", "middle");
      };
      name("Surplus over 10%", () => 0, (i) => over[i]); name("Within 10% of balance", (i) => over[i], (i) => top[i]); name("Shortage over 10%", (i) => top[i], () => 1);
      const you = window.R66.stage;
      if (you && you.start > 2026) {
        B.g.append("line").attr("class", "you").attr("x1", x(you.start)).attr("x2", x(you.start)).attr("y1", 0).attr("y2", B.h);
        svgText(B.g, x(you.start) + 4, -7, "you start", "lbl-ink2");
      }
      const k = B.g.append("g").attr("class", "yrmark"); k.append("line").attr("y1", -6).attr("y2", B.h); const kt = k.append("text").attr("y", -10).attr("text-anchor", "middle");
      time = { mark() { k.attr("transform", `translate(${x(st.y)},0)`); kt.text(st.y).attr("text-anchor", st.y > 2062 ? "end" : st.y < 2029 ? "start" : "middle"); } };
      time.mark();
      const yearAt = (ev) => Math.round(Math.min(2066, Math.max(2026, x.invert(d3.pointer(ev, B.g.node())[0]))));
      let drag = false;
      B.svg.style("touch-action", "pan-y").on("pointerdown", (ev) => { stop(); drag = true; B.svg.node().setPointerCapture(ev.pointerId); st.y = yearAt(ev); drawYear(); })
        .on("pointerup pointercancel", () => { drag = false; })
        .on("pointermove", (ev) => { const yr = yearAt(ev); if (drag && yr !== st.y) { st.y = yr; drawYear(); }
          const p = at(cell(), yr); Charts.tipShow(ev, String(yr), [{ color: css("--c1"), label: OUT[0][1], value: pct(p.short) }, { color: css("--mid"), label: OUT[1][1], value: pct(p.mid) },
            { color: css("--c2"), label: OUT[2][1], value: pct(p.over) }, { label: "Supply ÷ demand", value: `${fmt.x2(p.r)} (${fmt.x2(p.lo)}–${fmt.x2(p.hi)})` }]); })
        .on("pointerleave", Charts.tipHide);
    }
    function readUI() { drawTime(); drawYear(); $("#readReset").hidden = isMain(); }
    let playing = 0;
    const playIcon = (on) => { $("#yrPlay").innerHTML = Kit.icon(on ? "pause" : "play"); $("#yrPlay").setAttribute("aria-label", on ? "Pause" : "Play 2026 to 2066"); };
    function stop() { if (playing) { clearInterval(playing); playing = 0; playIcon(false); } }
    function play(from, to, ms) { stop(); st.y = from; drawYear(); playIcon(true); playing = setInterval(() => { if (st.y >= to) { stop(); return; } st.y += 1; drawYear(); }, ms); }
    segOn("#cAI", (v) => { st.ai = +v; readUI(); }); segOn("#cImg", (v) => { st.img = +v; readUI(); }); segOn("#cRet", (v) => { st.ret = +v; readUI(); });
    [["#cAI", st.ai], ["#cImg", st.img], ["#cRet", st.ret]].forEach(([id, v]) => segSet(id, v));
    $("#readReset").addEventListener("click", () => { st.ai = st.img = st.ret = 0; ["#cAI", "#cImg", "#cRet"].forEach((id) => segSet(id, 0)); readUI(); });
    $("#readLink").addEventListener("click", async () => { try { await navigator.clipboard.writeText(link()); Kit.toast("Link copied"); } catch (e) { Kit.toast("Could not copy the link"); } });
    $("#yrRange").addEventListener("input", (e) => { stop(); st.y = +e.target.value; drawYear(); });
    $("#yrPlay").addEventListener("click", () => (playing ? stop() : play(st.y >= 2066 ? 2026 : st.y, 2066, 110)));
    new Kit.Dropdown($("#stagePick"), { label: "Your career stage", value: window.R66.stage ? window.R66.stage.key : "",
      options: [{ value: "", label: "Not set" }, ...stages.map((s) => ({ value: s.key, label: s.key === "attending" ? "Already practicing" : `${s.start}, ${s.label.replace("Medical student, year ", "MS").replace("Radiology resident, ", "")}` }))],
      onChange: (v) => { window.R66.stage = stages.find((s) => s.key === v) || null; readUI(); } });

    // ---------------------------------------------------------------- finding 1: Medicare claims
    let imgView = "growth";
    const MOD = Object.fromEntries(CL.modalities.map((d) => [d.modality, d]));
    const SHORT = { "Radiography/fluoro": "Radiography", "Vascular ultrasound": "Vascular US", "Nuclear/PET": "Nuclear, PET", "Angio/IR guidance": "Angiography", Echocardiography: "Echo" };
    function imgChart() { if (imgView === "who") whoChart(); else growthChart(); }
    function growthChart() {
      const show = [["CT", "--c1"], ["MRI", "--c2"], ["Mammography", "--c3"], ["Ultrasound", "--c5"], ["Radiography/fluoro", "--c4"]], H = 300;
      const B = box("#imgChart", H, { t: 12, r: 118, b: 44, l: 44 }), yrs = d3.range(2013, 2026);
      const x = d3.scaleLinear([2013, 2025], [0, B.w]), y = d3.scaleLinear([0.7, 1.85], [B.h, 0]);
      B.g.append("g").attr("class", "gridline").call(d3.axisLeft(y).ticks(5).tickSize(-B.w).tickFormat(""));
      B.g.append("g").attr("class", "axis").attr("transform", `translate(0,${B.h})`).call(d3.axisBottom(x).tickValues([2013, 2017, 2021, 2025]).tickFormat(d3.format("d")).tickSizeOuter(0));
      B.g.append("g").attr("class", "axis").call(d3.axisLeft(y).ticks(5).tickFormat((v) => d3.format("+.0%")(v - 1).replace("-", "−"))).call((s) => s.select(".domain").remove());
      B.g.append("line").attr("class", "zero").attr("x2", B.w).attr("y1", y(1)).attr("y2", y(1));
      const rows = show.map(([k, c]) => ({ name: SHORT[k] || k, c: css(c), v: MOD[k].index, g: MOD[k].growth }));
      rows.push({ name: "All, age-adjusted", c: css("--ink"), v: CL.growth.index, g: CL.growth.medicare, w: 3 });
      rows.forEach((r) => B.g.append("path").attr("d", d3.line().x((d) => x(d)).y((d) => y(r.v[d]))(yrs)).attr("fill", "none").attr("stroke", r.c).attr("stroke-width", r.w || 2));
      const ends = rows.map((r) => ({ ...r, at: y(r.v[2025]) })).sort((a, b) => b.at - a.at);
      ends.forEach((e, i) => { if (i) e.at = Math.min(e.at, ends[i - 1].at - 15); });
      ends.forEach((e) => { svgText(B.g, B.w + 8, e.at + 4, e.name, e.w ? "lbl-ink" : "lbl-ink2"); });
      svgText(B.g, 0, B.h + 38, "Radiologist work per Medicare patient, change since 2013");
      const cur = B.g.append("line").attr("class", "zero").attr("y2", B.h).style("opacity", 0);
      B.g.append("rect").attr("width", B.w).attr("height", B.h).attr("fill", "transparent").on("pointermove", (ev) => {
        const yr = Math.round(x.invert(d3.pointer(ev)[0])); cur.attr("x1", x(yr)).attr("x2", x(yr)).style("opacity", 1);
        Charts.tipShow(ev, String(yr), rows.slice().sort((a, b) => b.v[yr] - a.v[yr]).map((r) => ({ color: r.c, label: r.name, value: fmt.chg(r.v[yr]) })));
      }).on("pointerleave", () => { cur.style("opacity", 0); Charts.tipHide(); });
    }
    function whoChart() {
      const rows = CL.modalities.map((d) => ({ ...d, all: d.rad_work + d.other_work })).filter((d) => d.all > 2).sort((a, b) => b.all - a.all), rh = 30;
      const B = box("#imgChart", rows.length * rh + 58, { t: 24, r: 48, b: 34, l: 100 }), x = d3.scaleLinear([0, d3.max(rows, (d) => d.all)], [0, B.w]);
      let lx = 0; [["Read by radiologists", "--c1"], ["Read by others", "--mid"]].forEach(([t, c]) => { B.g.append("rect").attr("x", lx).attr("y", -19).attr("width", 10).attr("height", 10).attr("fill", css(c)); svgText(B.g, lx + 15, -10, t); lx += 150; });
      rows.forEach((d, i) => {
        const yy = i * rh + 4, g = B.g.append("g"); svgText(g, -8, yy + 14, SHORT[d.modality] || d.modality, "lbl-ink", "end");
        if (d.rad_work > 0.1) g.append("rect").attr("x", 0).attr("y", yy).attr("height", 20).attr("width", Math.max(0, x(d.rad_work) - 2)).attr("fill", css("--c1"));
        g.append("rect").attr("x", d.rad_work > 0.1 ? x(d.rad_work) : 0).attr("y", yy).attr("height", 20).attr("width", x(d.other_work)).attr("fill", css("--mid"));
        svgText(g, x(d.all) + 6, yy + 14, pct(d.read_by_rad), "lbl-ink");
        g.append("rect").attr("x", -100).attr("y", yy - 5).attr("width", B.W).attr("height", rh).attr("fill", "transparent").call((s) => tipOn(s, d.modality,
          [{ color: css("--c1"), label: "Read by radiologists, 2025", value: pct(d.read_by_rad) }, { label: "In 2013", value: pct(d.read_by_rad_2013) }, { label: "Total work, million RVUs", value: d.all.toFixed(1) }]));
      });
      caption(B, B.h + 26, "Medicare work RVUs, 2025. Label: radiologists' share");
    }
    segOn("#imgView", (v) => { imgView = v; imgChart(); });

    // ---------------------------------------------------------------- finding 2: steps to an AI-first read
    const TIER = ["Normal chest films and similar", "Other radiographs, screening", "Most CT, MRI, US, NM", "Hardest remaining work"], STEP = ["Capable", "Validated", "FDA", "Paid", "Half of sites"];
    function tierChart() {
      const P = F.pipeline, rh = 58, B = box("#tierChart", 4 * rh + 62, { t: 26, r: 26, b: 36, l: 14 }), x = d3.scaleLinear([2022, 2082], [0, B.w]);
      const cs = ["--ramp-1", "--ramp-2", "--ramp-3", "--ramp-4", "--ink"].map(css);
      B.g.append("g").attr("class", "gridline").attr("transform", `translate(0,${4 * rh})`).call(d3.axisBottom(x).ticks(6).tickSize(-4 * rh).tickFormat(""));
      B.g.append("g").attr("class", "axis").attr("transform", `translate(0,${4 * rh})`).call(d3.axisBottom(x).tickValues([2030, 2040, 2050, 2060, 2070, 2080]).tickFormat(d3.format("d")).tickSizeOuter(0));
      let lx = 0; STEP.forEach((s, k) => { B.g.append("rect").attr("x", lx).attr("y", -20).attr("width", 10).attr("height", 10).attr("fill", cs[k]); const t = svgText(B.g, lx + 14, -11, s); lx += 26 + t.node().getComputedTextLength(); });
      P.p50.forEach((r, j) => {
        const yy = j * rh + 34; svgText(B.g, 0, yy - 15, TIER[j], "lbl-ink");
        B.g.append("line").attr("x1", x(r[0])).attr("x2", x(r[4])).attr("y1", yy).attr("y2", yy).attr("class", "track");
        r.forEach((v, k) => {
          B.g.append("rect").attr("x", x(v) - 6).attr("y", yy - 6).attr("width", 12).attr("height", 12).attr("fill", cs[k]).attr("class", "stepdot");
          B.g.append("rect").attr("x", x(v) - 12).attr("y", yy - 14).attr("width", 24).attr("height", 28).attr("fill", "transparent").call((s) => tipOn(s, `${TIER[j]}: ${STEP[k].toLowerCase()}`,
            [{ color: cs[k], label: "Median year", value: String(Math.round(v)) }, { label: "80% range", value: `${Math.round(P.p10[j][k])}–${P.p90[j][k] > 2100 ? "after 2100" : Math.round(P.p90[j][k])}` }]));
        });
        svgText(B.g, x(r[3]), yy + 19, `paid ${Math.round(r[3])}`, "lbl-ink2", "middle");
      });
      svgText(B.g, 0, 4 * rh + 34, "Median year. Point at a square for its range");
    }

    // ---------------------------------------------------------------- finding 3: from today's demand to tomorrow's
    let sY = "2045", sS = "all";
    function stepChart() {
      const d = G.steps[sS][sY], M = [["Today", 1, "end"], ["Growth and aging", d.baseline], ["Time AI saves", d.saved], ["New work from AI", d.created], ["Market response", d.market], [`Demand ${sY}`, d.demand, "end"], [`Supply ${sY}`, d.supply, "sup"]];
      const rh = 34, B = box("#stepChart", M.length * rh + 30, { t: 4, r: 52, b: 26, l: Math.min(168, $("#stepChart").clientWidth * 0.4) }), x = d3.scaleLinear([0, 1.62], [0, B.w]);
      B.g.append("line").attr("class", "zero").attr("x1", x(1)).attr("x2", x(1)).attr("y2", M.length * rh);
      let run = 0;
      M.forEach(([t, v, kind], i) => {
        const yy = i * rh + 6, a = kind ? 0 : Math.min(run, run + v), b = kind ? v : Math.max(run, run + v);
        svgText(B.g, -8, yy + 15, t, "lbl-ink", "end");
        const c = kind === "sup" ? css("--c2") : kind ? css("--c1") : v > 0 ? css("--ramp-1") : css("--axis");
        B.g.append("rect").attr("y", yy).attr("height", 22).attr("x", x(a)).attr("width", Math.max(1, x(b) - x(a))).attr("fill", c).call((s) => tipOn(s, t, [{ color: c, label: kind ? "Index, 2026 demand = 1" : "Change, share of 2026 demand", value: kind ? v.toFixed(2) : d3.format("+.0%")(v).replace("-", "−") }]));
        svgText(B.g, x(b) + 6, yy + 15, kind ? v.toFixed(2) : d3.format("+.0%")(v).replace("-", "−"), "lbl-ink");
        run = kind ? v : run + v;
      });
      caption(B, M.length * rh + 20, "Mean over futures, 2026 demand = 1");
    }
    segOn("#stepYear", (v) => { sY = v; stepChart(); }); segOn("#stepScope", (v) => { sS = v; stepChart(); });

    // ---------------------------------------------------------------- finding 5: daily reads for the same income
    function feeChart() {
      const L = X.labor, rows = [["Fees hold", "0.0"], ["Payers take back half", "0.5"], ["Payers take back all", "1.0"]], rh = 58;
      const B = box("#feeChart", rows.length * rh + 34, { t: 4, r: 56, b: 30, l: Math.min(168, $("#feeChart").clientWidth * 0.4) }), x = d3.scaleLinear([0, 1.5], [0, B.w]);
      rows.forEach(([t, k], i) => {
        const yy = i * rh + 6; svgText(B.g, -8, yy + 26, t, "lbl-ink", "end");
        ["2035", "2045"].forEach((yr, j) => {
          const v = L.fees_non_tai[k][yr].volume, all = L.fees[k][yr].volume.p50, c = css(j ? "--c1" : "--ramp-1");
          B.g.append("rect").attr("x", 0).attr("y", yy + j * 21).attr("height", 19).attr("width", x(v.p50)).attr("fill", c)
            .call((s) => tipOn(s, `${t}, ${yr}`, [{ color: c, label: "Daily reads for the same income", value: `${fmt.x2(v.p50)}×` }, { label: "Including transformative AI", value: `${fmt.x2(all)}×` }]));
          svgText(B.g, x(v.p50) + 6, yy + j * 21 + 14, `${fmt.x2(v.p50)}×`, "lbl-ink"); svgText(B.g, 6, yy + j * 21 + 14, yr, j ? "in-bar" : "in-bar dark");
        });
      });
      B.g.append("line").attr("class", "zero").attr("x1", x(1)).attr("x2", x(1)).attr("y2", rows.length * rh);
      caption(B, rows.length * rh + 22, "Daily reads needed for the same income, 2026 = 1");
    }

    // ---------------------------------------------------------------- how sure: every alternative as one square
    let rY = "2045";
    function robChart() {
      const R = F.robust, all = [...Object.entries(R.priors).map(([k, v]) => ({ k, v, t: "Assumption" })), ...Object.entries(R.structures).filter(([k, v]) => k !== "base" && !v.counterfactual).map(([k, v]) => ({ k, v, t: "Model design" }))];
      const narrow = $("#robChart").clientWidth < 520, sz = narrow ? 11 : 14, step = narrow ? 0.03 : 0.02, B0 = $("#robChart").clientWidth, m = { t: narrow ? 76 : 58, r: 14, b: 40, l: 14 };
      const x = d3.scaleLinear([0, 0.8], [0, B0 - m.l - m.r]), bins = d3.group(all.sort((a, b) => (a.k === "main") - (b.k === "main") || a.v[rY].p_over - b.v[rY].p_over), (d) => Math.round(d.v[rY].p_over / step));
      const tall = d3.max([...bins.values()], (b) => b.length), B = box("#robChart", tall * (sz + 2) + m.t + m.b, m);
      B.g.append("g").attr("class", "axis").attr("transform", `translate(0,${B.h})`).call(d3.axisBottom(x).ticks(narrow ? 4 : 8).tickFormat(d3.format(".0%")).tickSizeOuter(0));
      const pos = {};
      bins.forEach((b, i) => b.forEach((d, j) => {
        const cx = x(i * step), cy = B.h - (j + 1) * (sz + 2), main = d.k === "main", cl = /^claims_|medicare_trend/.test(d.k), c = main ? css("--ink") : cl ? css("--c3") : css("--ramp-1"); pos[d.k] = [cx, cy];
        B.g.append("rect").attr("x", cx - sz / 2).attr("y", cy).attr("width", sz).attr("height", sz).attr("fill", c).attr("class", "rob").call((s) => tipOn(s, main ? "Main forecast" : d.v.label,
          [{ color: c, label: `Surplus chance in ${rY}`, value: pct(d.v[rY].p_over) }, { label: "Without transformative AI", value: pct(d.v[rY].p_over_non_tai) }, { label: d.t, value: "" }]));
      }));
      const lab = (k, t, row, anchor = "middle") => { const p = pos[k]; if (!p) return; const ty = -m.t + 14 + row * 17; B.g.append("line").attr("class", "lead-l").attr("x1", p[0]).attr("x2", p[0]).attr("y1", ty + 4).attr("y2", p[1] - 2); svgText(B.g, p[0] + (anchor === "start" ? 0 : anchor === "end" ? 4 : 0), ty, t, "lbl-ink2", anchor); };
      lab("favorable", narrow ? "Slow AI, fast growth" : "Slow AI and fast imaging growth", 0, "start"); lab("main", "Main forecast", narrow ? 2 : 1, "start"); lab("shortage_only", "No surplus work returns", narrow ? 3 : 2, "middle"); lab("unfavorable", narrow ? "Fast AI, slow growth" : "Fast AI and slow imaging growth", narrow ? 1 : 0, "end");
      let lx = 0; [["--ramp-1", "Other assumptions, designs"], ["--c3", "From Medicare claims"]].forEach(([c, t]) => { B.g.append("rect").attr("x", lx).attr("y", B.h + 25).attr("width", 10).attr("height", 10).attr("fill", css(c)); const e = svgText(B.g, lx + 15, B.h + 34, t); lx += 30 + e.node().getComputedTextLength(); });
    }
    segOn("#robYear", (v) => { rY = v; robChart(); });

    // ---------------------------------------------------------------- follow-up: how each sign moves the 2045 chance
    function signChart() {
      const base = SUM[2045].p_oversupply;
      const NAME = [[/^AI saves >15%/, "AI saves over 15% of radiologist time by 2031"], [/^AI-first reads paid for through tier 2/, "Payment for AI-first reads of all radiographs before 2035"], [/^AI-first reading exceeds/, "AI-first reading passes 5% of interpretation by 2033"],
        [/bottom third.*in 2026/, "Imaging per person grows under 0.8% a year"], [/top third.*in 2026/, "Imaging per person grows over 1.7% a year"], [/not paid for/, "No payment for AI-first radiographs until after 2045"], [/^AI saves <5%/, "AI saves under 5% of radiologist time by 2031"]];
      const rows = NAME.map(([re, t]) => { const r = X.signposts.find((s) => re.test(s.label)); return r && { t, p: r.p_over_2045, n: r.share }; }).filter(Boolean).sort((a, b) => b.p - a.p);
      $("#signChart").innerHTML = `<div class="sg-h"><span>If this happens</span><span>Surplus chance in 2045, from ${pct(base)}</span></div>` + rows.map((r) => {
        const a = Math.min(base, r.p), w = Math.abs(r.p - base), up = r.p > base;
        return `<div class="sg" data-tip="${pct(r.n)} of simulated futures"><span>${r.t}</span><span class="sg-t"><i class="${up ? "up" : "dn"}" style="left:${a * 100}%;width:${w * 100}%"></i><u style="left:${base * 100}%"></u></span><b>${pct(r.p)}</b></div>`;
      }).join("");
    }

    function drawAll() { readUI(); imgChart(); tierChart(); stepChart(); feeChart(); robChart(); signChart(); }
    drawAll();
    new MutationObserver(drawAll).observe(document.documentElement, { attributes: true, attributeFilter: ["data-mode"] });
    let t = 0, lw = window.innerWidth;
    window.addEventListener("resize", () => { if (Math.abs(window.innerWidth - lw) < 24) return; lw = window.innerWidth; clearTimeout(t); t = setTimeout(drawAll, 180); });
    // first visit to the panel: run the years once, from today to 2045
    if (!reduced && !q.has("y") && isMain() && !document.hidden) play(2026, 2045, 90);
  };
  if (window.R66) start(); else window.addEventListener("r66", start, { once: true });
})();
