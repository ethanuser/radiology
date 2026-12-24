#!/usr/bin/env python3
"""Build the LaTeX manuscript body from report/REPORT.src.md.

    python paper/build_tex.py        # writes paper/generated/{body,appendix,unicode}.tex
    make -C paper                    # this, then latexmk -> paper/build/main.pdf

* `{{ expr }}` placeholders are filled from the model outputs exactly as tools/build_docs.py does for REPORT.md.
* `[@key]` citations (model/references.py keys) become `\\citep{...}` with the Better BibTeX keys of
  paper/references.bib, which Zotero auto-exports (tools/zotero_sync.py maps one to the other by DOI/URL/title).
* "Figure N" becomes `\\figref{fig:N}` (red link; numbered by LaTeX in order of appearance) and each caption ends
  with `\\backlink{fig:N}`, a link back to the figure's first mention. "§4.3" becomes `\\secref{4.3}` (red link).
* The mermaid model diagram is replaced by the TikZ drawing in paper/model_diagram.tex.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import build_docs as bd  # noqa: E402  (loads outputs/ and the placeholder context)
from zotero_sync import BIB, source_to_bib  # noqa: E402

OUT = ROOT / "paper" / "generated"
REPO = "https://github.com/ethanuser/radiology/blob/main/"
SEC_LABELS = {key: label.lstrip("§") for key, (_, label) in bd.SECTIONS.items()}

# Non-ASCII characters in the report and their pdfLaTeX forms.
UNICODE = {
    "–": "--", "—": "---", "−": r"\ensuremath{-}", "÷": r"\ensuremath{\div}", "×": r"\ensuremath{\times}",
    "≈": r"\ensuremath{\approx}", "≥": r"\ensuremath{\geq}", "≤": r"\ensuremath{\leq}", "→": r"\ensuremath{\rightarrow}",
    "←": r"\ensuremath{\leftarrow}", "↑": r"\ensuremath{\uparrow}", "↓": r"\ensuremath{\downarrow}",
    "±": r"\ensuremath{\pm}", "σ": r"\ensuremath{\sigma}", "τ": r"\ensuremath{\tau}", "η": r"\ensuremath{\eta}",
    "β": r"\ensuremath{\beta}", "α": r"\ensuremath{\alpha}", "μ": r"\ensuremath{\mu}", "λ": r"\ensuremath{\lambda}",
    "ρ": r"\ensuremath{\rho}", "Δ": r"\ensuremath{\Delta}", "δ": r"\ensuremath{\delta}", "γ": r"\ensuremath{\gamma}",
    "κ": r"\ensuremath{\kappa}", "θ": r"\ensuremath{\theta}", "ε": r"\ensuremath{\varepsilon}", "π": r"\ensuremath{\pi}",
    "²": r"\textsuperscript{2}", "³": r"\textsuperscript{3}", "½": r"\ensuremath{\tfrac12}", "¼": r"\ensuremath{\tfrac14}",
    "°": r"\ensuremath{^\circ}", "∞": r"\ensuremath{\infty}", "≠": r"\ensuremath{\neq}", "∝": r"\ensuremath{\propto}",
    "√": r"\ensuremath{\surd}", "∑": r"\ensuremath{\sum}", "⇒": r"\ensuremath{\Rightarrow}", "‰": r"\textperthousand{}",
    "“": "``", "”": "''", "‘": "`", "’": "'", "…": r"\ldots{}", " ": "~", " ": r"\,", "‑": "-", "‐": "-",
    "✓": r"\checkmark{}", "✗": r"\ensuremath{\times}", "≳": r"\ensuremath{\gtrsim}", "≲": r"\ensuremath{\lesssim}",
    "×": r"\ensuremath{\times}", "é": r"\'e", "ö": r"\"o", "ü": r"\"u", "è": r"\`e", "á": r"\'a", "ó": r"\'o",
    "ñ": r"\~n", "ç": r"\c{c}", "§": r"\S{}", "†": r"\textdagger{}", "↳": r"\ensuremath{\hookrightarrow}", "·": ", ", "•": "", "↩": "",
}


def key_table() -> str:
    """Manuscript Table 1: headline results in two layers, the stall, trend and fast regimes (renormalized) and all futures."""
    sm, snt, mkt, rb, num, pct = bd.sm, bd.snt, bd.mkt, bd.rb, bd.num, bd.pct
    ys = [2030, 2035, 2045, 2055, 2066]
    band = lambda t, k, f: [f"{f(t[y][k + '_p50'])} ({f(t[y][k + '_p10'])}–{f(t[y][k + '_p90'])})" for y in ys]  # noqa: E731
    f2 = lambda v: num(v, 2)  # noqa: E731
    so = rb["structures"]["shortage_only"]
    out = ["| Quantity | " + " | ".join(map(str, ys)) + " |", "|---|" + "---|" * len(ys)]
    for title, t, nt in ((f"**Stall, trend and fast AI ({pct(1 - bd.x['tai_split']['2045']['weight'])} of futures)**", snt, True),
                         ("**All futures, including transformative AI**", sm, False)):
        out.append(f"| {title} |" + " |" * len(ys))
        rows = [("FTE demand", band(t, "demand", f2)),
                (f"Supply ÷ demand (2026: {num(mkt['main']['ratio2026']['p50'])})", band(t, "ratio", f2)),
                ("AI productivity", band(t, "productivity", f2)),
                ("AI-first or autonomous share of interpretive work", [pct(t[y]["autonomous_p50"]) for y in ys]),
                ("P(meaningful oversupply)", [f"**{pct(t[y]['p_oversupply'])}**" for y in ys]),
                ("P(meaningful oversupply) if surpluses are not absorbed",
                 [pct(so[str(y)]["p_over_non_tai" if nt else "p_over"]) for y in ys]),
                ("P(shortage worse than 10%)", [pct(t[y]["p_shortage_10"]) for y in ys])]
        out += [f"| {lab} | " + " | ".join(v) + " |" for lab, v in rows]
    out.append("| FTE supply, in units of 2026 demand (all futures) | " + " | ".join(band(sm, "supplyd", f2)) + " |")
    return "\n".join(out)


def career_table() -> str:
    """Manuscript Table 2: oversupply risk by training stage in fall 2026, both layers (stall–fast / all futures)."""
    pct = bd.pct
    two = lambda r, k: f"{pct(r[k + '_nt'])} / {pct(r[k])}"  # noqa: E731
    keep = ("Pre-med (college junior)", "Medical student, year 1", "Medical student, year 4", "Radiology resident, R1",
            "Radiology resident, R4", "Practicing radiologist")
    out = ["| Stage in fall 2026 | Typical first attending year | P(meaningful oversupply) at start | 10 years in | 20 years in "
           "| In at least one year to 2066 |", "|---|---|---|---|---|---|"]
    for r in bd.x["stages"]:
        if r["label"] in keep:
            out.append(f"| {r['label']} | {r['start']} | {two(r, 'entry_p_over')} | {two(r, 'y10_p_over')} | "
                       f"{two(r, 'y20_p_over')} | {two(r, 'p_any_over_career')} |")
    return "\n".join(out)


def stage(label: str) -> dict:
    """The report's career-stage row for a training stage, e.g. stage('Radiology resident, R4')."""
    return next(r for r in bd.x["stages"] if r["label"] == label)


def top_drivers(metric: str = "pOver2045", skip: int = 1, k: int = 3) -> str:
    """'a, b and c': the assumption groups with the largest tornado swings for a metric, after the first `skip`."""
    groups = sorted(bd.tor, key=lambda g: -bd.tor[g][f"{metric}_swing"])[skip:skip + k]
    names = [g if g[1:2].isupper() else g[:1].lower() + g[1:] for g in groups]
    return ", ".join(names[:-1]) + " and " + names[-1]


def fill(src: Path = ROOT / "report" / "REPORT.src.md") -> str:
    """A report source with every placeholder filled; section marks become LaTeX links."""
    bd.CTX["m"] = lambda key: rf"\textsuperscript{{\secref{{{SEC_LABELS[key]}}}}}"
    bd.CTX["anchor"] = lambda key: ""
    bd.CTX.update(key_table=key_table, career_table=career_table, stage=stage, top_drivers=top_drivers)
    return bd.fill(src.read_text())


def cite_keys(md: str) -> tuple[str, set[str]]:
    """[@a; @b] with references.py keys -> [@bibA; @bibB] with Better BibTeX keys."""
    used = set(re.findall(r"@([A-Za-z0-9_]+)", " ".join(re.findall(r"\[(@[^\]]+)\]", md))))
    unknown = sorted(k for k in used if k not in bd.REFERENCES)
    if unknown:
        raise SystemExit(f"unknown citation keys: {', '.join(unknown)}")
    mapping = source_to_bib(used)
    missing = sorted(used - set(mapping))
    if missing:
        print(f"not yet in {BIB.name}, taken from model/references.py (run tools/zotero_sync.py with Zotero open to add them): "
              f"{', '.join(missing)}")
        mapping.update({k: pending_key(k) for k in missing})

    # Keys with characters LaTeX cannot take (e.g. "&" from "Centers for Medicare & Medicaid Services") are cited
    # under a cleaned key; write_clean_keys() copies those entries to generated/clean_keys.bib.
    mapping = {k: clean_key(v) for k, v in mapping.items()}

    def rep(m):
        return "[" + "; ".join("@" + mapping[k.strip().lstrip("@")] for k in m.group(1).split(";")) + "]"

    return re.sub(r"\[(@[^\]]+)\]", rep, md), used


def pending_key(key: str) -> str:
    return "pending" + re.sub(r"[^A-Za-z0-9]", "", key)


def write_pending() -> int:
    """Entries of model/references.py that Zotero has not exported yet, as generated/pending.bib, so the paper builds without Zotero."""
    esc = lambda t: re.sub(r"([&%#_])", r"\\\1", str(t))  # noqa: E731

    def author(a):  # "Christensen EW" -> "Christensen, E. W."; an organization stays whole in braces
        m = re.fullmatch(r"(.+?) ([A-Z]{1,3})", a)
        return f"{m[1]}, {' '.join(c + '.' for c in m[2])}" if m else "{" + esc(a) + "}"

    out = []
    for k in sorted(set(bd.REFERENCES) - set(source_to_bib(set(bd.REFERENCES)))):
        r = bd.REFERENCES[k]
        year = r.get("year") or (re.findall(r"(?:19|20)\d\d", " ".join(str(r.get(f) or "") for f in ("posted", "published", "updated", "accessed"))) or [""])[0]
        f = {"title": "{" + esc(r["title"]) + "}", "author": " and ".join(author(a) for a in r["authors"]), "year": year,
             "journal": esc(r.get("journal") or ""), "volume": r.get("vol"), "number": r.get("issue") or r.get("number"),
             "pages": str(r.get("pages") or "").replace("-", "--"), "doi": r.get("doi"), "url": None if r.get("doi") else r.get("url"),
             "publisher": esc(r.get("site") or r.get("server") or r.get("publisher") or "")}
        kind = "article" if r["type"] == "journal" else "misc"
        if kind == "misc":
            f["howpublished"] = f.pop("publisher")
        out.append(f"@{kind}{{{pending_key(k)},\n" + ",\n".join(f"  {a} = {{{b}}}" for a, b in f.items() if b) + "\n}")
    (OUT / "pending.bib").write_text("% Generated by paper/build_tex.py from model/references.py: sources not yet in the Zotero export\n\n"
                                     + "\n\n".join(out) + "\n")
    return len(out)


def clean_key(key: str) -> str:
    return re.sub(r"[^A-Za-z0-9:_.-]", "", key)


def write_version() -> None:
    """generated/version.tex: \\modelversion for the PDFs' cover pages, from model/version.py."""
    from model.version import VERSION
    OUT.mkdir(exist_ok=True)
    (OUT / "version.tex").write_text(f"\\newcommand{{\\modelversion}}{{{VERSION}}}\n")


def write_clean_keys() -> int:
    """Copy .bib entries whose key needs cleaning to generated/clean_keys.bib under the cleaned key."""
    out = []
    for entry in re.split(r"(?m)^(?=@)", BIB.read_text())[1:]:
        m = re.match(r"(@\w+\{)([^,\s]+),", entry)
        if m and clean_key(m.group(2)) != m.group(2):
            out.append(m.group(1) + clean_key(m.group(2)) + "," + entry[m.end():])
    (OUT / "clean_keys.bib").write_text("% Generated by paper/build_tex.py from references.bib (keys LaTeX cannot take)\n\n"
                                        + "".join(out))
    return len(out)


LINE_CHARS = 112   # characters of \footnotesize text across the text width, less column padding


def _cells(row: str) -> list[str]:
    return [c.strip() for c in row.strip().strip("|").split("|")]


def _plain(cell: str) -> str:
    """Roughly what a cell prints: citations become short superscripts, markup disappears."""
    # a cell holding only citations prints full-size numbers ("69, 77, 114"), breakable after each comma
    if re.fullmatch(r"(\[@[^\]]*\][,;\s]*)+", cell.strip()):
        return " ".join("xxxx" for _ in range(cell.count("@")))
    # otherwise a citation group is one superscript that cannot break: about two characters per reference
    cell = re.sub(r"\[@[^\]]*\]", lambda m: "x" * (2 * m.group(0).count("@") + 1), cell)
    cell = re.sub(r"\\allowbreak\{\}", "", cell)
    cell = re.sub(r"\\(?:secref|figref)\{([^}]*)\}", r"§\1", cell)
    cell = re.sub(r"\$([^$]*)\$", lambda m: re.sub(r"\\[a-zA-Z]+|[{}^_]", "", m.group(1)), cell)
    return re.sub(r"\*\*|[`*]", "", cell)


def table_widths(m: re.Match) -> str:
    """Size pipe-table columns by content. Pandoc takes relative widths from the separator's dashes when a row is
    long, and splits equally otherwise; here every column gets at least its longest word (so words never break
    mid-word), and the rest of the line goes to the columns whose text would otherwise wrap most."""
    block = m.group(0)
    rows = block.rstrip("\n").split("\n")
    if len(rows) < 2 or not re.fullmatch(r"\|?[\s:|-]+\|?", rows[1]) or max(map(len, rows)) <= 72:
        return block
    seps = _cells(rows[1])
    n = len(seps)
    cells = [_cells(r) for i, r in enumerate(rows) if i != 1]
    col = [[_plain(r[k]) for r in cells if k < len(r)] for k in range(n)]
    # printed width in "average characters": digits, capitals and dashes are wider than an average letter
    wid = lambda t: len(t) + 0.15 * sum(ch.isdigit() or ch.isupper() or ch in "–—%" for ch in t)  # noqa: E731
    # numeric columns ("1.00 (0.92–1.05)", "27%", "13% / 29%") keep their full width when it fits: numbers should not wrap
    avail = (132 - 1.4 * (n - 1)) if n >= 8 else (LINE_CHARS - 2.0 * (n - 1))
    numeric = [sum(ch.isdigit() for c in cs[1:] for ch in c) >= 0.5 * max(1, sum(len(c.replace(" ", "")) for c in cs[1:]))
               for cs in col]

    def _tokens(c: str, is_num: bool) -> list[str]:
        if is_num:
            c = re.sub(r"(\d+%)\s*/\s*(\d+%)", r"\1/\2", c)
            return re.split(r"\s+", c)
        return re.split(r"[\s/]+", c)

    word = [max(max((wid(w) for w in _tokens(c, numeric[k])), default=1) for c in col[k]) + 1 for k in range(n)]
    want = [max(max(map(wid, cs)), 3) + 1 for cs in col]
    if sum(want) <= avail:
        width = want
    else:
        width = [float(w) for w in word]

        def give(cols, cap):
            """Share the spare line among `cols` in proportion to how much text each still has to wrap (damped),
            up to min(its full width, cap)."""
            spare = avail - sum(width)
            need = {k: max(min(want[k], cap) - width[k], 0) ** 0.6 for k in cols}
            total = sum(need.values())
            if spare > 0 and total:
                for k in cols:
                    width[k] = min(width[k] + spare * need[k] / total, want[k], max(cap, width[k]))

        # text columns first (labels that wrap to three lines read worst), up to ~40% of the line each;
        # numeric columns then take what is left, and only then do text columns grow further
        text = [k for k in range(n) if not numeric[k]]
        give(text, 0.4 * avail)
        give([k for k in range(n) if numeric[k]], avail)
        give(text, avail)
    dashes = [max(3, round(200 * w / sum(width))) for w in width]
    rows[1] = "|" + "|".join((":" if sep.startswith(":") else "") + "-" * d + (":" if sep.endswith(":") else "")
                             for d, sep in zip(dashes, seps)) + "|"
    return "\n".join(rows) + ("\n" if block.endswith("\n") else "")


def md_cells_to_tex(cells: list[str]) -> list[str]:
    """Convert many markdown snippets to LaTeX with one pandoc call."""
    sep = "PANDOCCELLSEPARATOR"
    # empty cells get a placeholder ("~" would start a definition list); a leading ":" is escaped for the same reason
    tex = pandoc(f"\n\n{sep}\n\n".join(re.sub(r"^([:~])", r"\\\1", c.strip()) if c.strip() else "EMPTYCELL"
                                         for c in cells))
    out = [t.strip() for t in tex.split(sep)]
    assert len(out) == len(cells), "cell separator lost in pandoc output"
    return ["" if t == "EMPTYCELL" else t for t in out]


def group_title(g: str) -> str:
    """'ai_capability' -> 'AI capability'."""
    words = g.replace("_", " ").split()
    words = [w.upper() if w.lower() in ("ai", "fda", "us", "ed", "cms") else w for w in words]
    t = " ".join(words)
    return t[:1].upper() + t[1:]


def param_table(m: re.Match) -> str:
    """Appendix A: one compact row per parameter, its sources and notes on a full-width line underneath, rows
    grouped under the parameter group. (As a plain table the notes column, up to 1,500 characters, made rows
    taller than a page.)"""
    rows = m.group(0).rstrip("\n").split("\n")
    head = _cells(rows[0])
    body = [_cells(r) for r in rows[2:]]
    gi, ni = head.index("Group"), head.index("Sources & notes")
    keep = [k for k in range(len(head)) if k not in (gi, ni)]

    def notes_md(c: str) -> str:
        # leading "[@a], [@b] Text..." -> "Text...[@a; @b]" (superscripts after the text, as elsewhere)
        lead = re.match(r"\s*((?:\[@[^\]]+\][,;\s]*)+)", c)
        if not lead:
            return c
        keys = re.findall(r"@([^\];\s]+)", lead.group(1))
        rest = c[lead.end():].strip()
        return (rest + " " if rest else "Sources:") + "[" + "; ".join("@" + k for k in keys) + "]"

    flat = [h for k, h in enumerate(head) if k in keep]
    for r in body:
        flat += [r[k] for k in keep] + [notes_md(r[ni])]
    tex = md_cells_to_tex(flat)
    hdr, tex = tex[:len(keep)], tex[len(keep):]
    hdr = ["Grade" if h == "Evidence" else h for h in hdr]   # E/A/S, defined above the table
    per = len(keep) + 1
    fracs = {"Parameter": 0.31, "Distribution": 0.28, "P10 / P50 / P90": 0.21, "Unit": 0.12, "Evidence": 0.08}
    spec = "".join(rf">{{\raggedright\arraybackslash}}p{{(\linewidth - {2 * (len(keep) - 1)}\tabcolsep) * "
                   rf"\real{{{fracs.get(head[k], 1 / len(keep)):.2f}}}}}" for k in keep)
    out = [r"{\footnotesize", r"\begin{longtable}{@{}" + spec + "@{}}", r"\toprule",
           " & ".join(rf"\textbf{{{h}}}" for h in hdr) + r" \\", r"\midrule\endhead",
           r"\bottomrule\endlastfoot"]
    group = None
    for i, r in enumerate(body):
        cells = tex[i * per:(i + 1) * per]
        if r[gi] != group:
            group = r[gi]
            if i:
                out.append(r"\addlinespace[4pt]")
            out.append(rf"\multicolumn{{{len(keep)}}}{{@{{}}l}}{{\normalsize\textbf{{{group_title(group)}}}}} \\*")
            out.append(r"\addlinespace[1pt]")
        if not cells[-1].strip():
            out.append(" & ".join(cells[:-1]) + r" \\")
            out.append(r"\addlinespace[2pt]\arrayrulecolor{black!15}\midrule\arrayrulecolor{black}\addlinespace[1pt]")
            continue
        out.append(" & ".join(cells[:-1]) + r" \\*")
        out.append(rf"\multicolumn{{{len(keep)}}}{{@{{\hspace{{1em}}}}p{{\linewidth-1em}}@{{}}}}"
                   rf"{{\scriptsize\color{{black!78}}{cells[-1]}}} \\")
        out.append(r"\addlinespace[2pt]\arrayrulecolor{black!15}\midrule\arrayrulecolor{black}\addlinespace[1pt]")
    out[-1] = r"\addlinespace[2pt]"
    out += [r"\end{longtable}", "}"]
    return "\n```{=latex}\n" + "\n".join(out) + "\n```\n"


def prepare(md: str) -> tuple[str, str]:
    """Markdown fixes before pandoc. Returns (body, appendix)."""
    # Title, subtitle and the web-only reading note are replaced by the LaTeX front matter.
    md = md[md.index("<!-- BODY -->") + 13:] if "<!-- BODY -->" in md else md[md.index("## Summary"):]
    md = re.sub(r"(?m)^---\s*$", "", md)                                # horizontal rules
    # "$\kappa=$1.20": pandoc will not close math right before a digit, so move the number inside
    md = re.sub(r"\$([^$\n]*[=<>])\$(\d[\d.]*)", r"$\1\2$", md)
    md = re.sub(r"<a name=\"[^\"]*\"></a>", "", md)

    # Section labels from the numbers in the headings: "### 4.6 Uncertainty" -> {#sec:4.6}
    labels = set()

    def head(m):
        hashes, num, title = m.group(1), m.group(2), m.group(3)
        num = num.rstrip(".")
        labels.add(num)
        return f"{hashes} {m.group(2)} {title} {{#sec:{num}}}"

    md = re.sub(r"(?m)^(#{2,4}) ((?:Appendix )?[0-9A-Z]+(?:\.[0-9]+)*\.?) (.+?)\s*$",
                lambda m: head(m) if not m.group(2).startswith("Appendix") else
                f"{m.group(1)} {m.group(2)} {m.group(3)} {{#sec:{m.group(2).split()[1].rstrip('.')}}}", md)
    labels |= {m for m in re.findall(r"\{#sec:([^}]+)\}", md)}
    md = re.sub(r"(?m)^(#{2,4} [A-Za-z][^{\n]*)$", r"\1 {.unnumbered}", md)  # Summary etc.

    # "§4.3" -> link when the section exists (keeps the text otherwise, e.g. a sub-point like §3.1)
    md = re.sub(r"§(\d+(?:\.\d+)?)", lambda m: rf"\secref{{{m.group(1)}}}" if m.group(1) in labels else m.group(0), md)

    # Tables with a "Table: Table N. caption" line: label tab:N, red "Table N" links, caption back-link.
    tabnums = re.findall(r"(?m)^Table: Table (\d+)\.", md)
    md = "\n".join(ln if ln.startswith("Table:") else
                   re.sub(r"\bTable (\d+)\b", lambda m: rf"\tabref{{tab:{m.group(1)}}}" if m.group(1) in tabnums
                          else m.group(0), ln) for ln in md.split("\n"))
    md = re.sub(r"(?m)^Table: Table (\d+)\.\s*(.*)$", r"Table: \2 \\backlink{tab:\1} {#tab:\1}", md)

    # Figures: label from the caption's number, caption ends with a back-link to the first mention.
    fignums = []

    def fig(m):
        num, cap, path = m.group(1), m.group(2).strip(), m.group(3)
        fignums.append(num)
        return f"![{cap} \\backlink{{fig:{num}}}]({Path(path).stem}){{#fig:{num}}}"   # no extension: pdfLaTeX takes the vector .pdf

    md = re.sub(r"!\[Figure (\d+[a-z]?)\.\s*(.*?)\]\((figures/[^)]+)\)", fig, md, flags=re.S)
    md = re.sub(r"\bFigure (\d+[a-z]?)\b", lambda m: rf"\figref{{fig:{m.group(1)}}}" if m.group(1) in fignums
                else m.group(0), md)
    # A figure the text never mentions gets "(Figure N)" at the end of the nearest text paragraph (the one above,
    # or below when a heading or table sits directly above), so the caption's back-link has somewhere to go.
    lines = md.split("\n")
    is_text = lambda s: s.strip() and not re.match(r"\s*(#|!\[|\||```|\\begin|\\end|>)", s)  # noqa: E731
    for num in fignums:
        if any(rf"\figref{{fig:{num}}}" in ln for ln in lines):
            continue
        i = next(k for k, ln in enumerate(lines) if f"{{#fig:{num}}}" in ln)
        j = i - 1
        while j >= 0 and (not lines[j].strip() or lines[j].lstrip().startswith("![")):
            j -= 1
        if j < 0 or not is_text(lines[j]):
            j = i + 1
            while j < len(lines) and not is_text(lines[j]):
                j += 1
            while j + 1 < len(lines) and lines[j + 1].strip() and is_text(lines[j + 1]):
                j += 1
        ref, ln = rf" (\figref{{fig:{num}}})", lines[j].rstrip()
        lines[j] = ln[:-1] + ref + ln[-1] if ln.endswith((".", ":")) else ln + ref
    md = "\n".join(lines).replace("(#appendix-a)", "(#sec:A)")
    md = re.sub(r"(\\figref\{[^}]+\})\) \((?=\\figref)", r"\1; ", md)   # (Figure 2) (Figure 4) -> (Figure 2; Figure 4)

    # The mermaid flowchart -> TikZ figure
    md = re.sub(r"```mermaid.*?```", "\\\\begin{figure}[tbp]\\\\centering\\\\input{model_diagram}"
                "\\\\caption{Model structure: the five components, the market adjustment and the feedback loops.}"
                "\\\\label{fig:model}\\\\end{figure}", md, flags=re.S)

    md = re.sub(r"(?m)(?:^\|.*\n?)+", lambda m: param_table(m) if "Sources & notes" in m.group(0).split("\n")[0]
                else table_widths(m), md)

    # Narrow table columns: let "a/b/c" and "f(x=1," break after the slash or bracket
    md = re.sub(r"(?m)^\|.*$", lambda m: re.sub(r"(?<=[A-Za-z])/(?=[A-Za-z])", r"/\\allowbreak{}",
                re.sub(r"(?<=[A-Za-z])\((?=[a-z]+=)", r"(\\allowbreak{}", m.group(0))) if "`" not in m.group(0) else m.group(0), md)

    # Repository-relative links -> GitHub
    md = re.sub(r"\]\((?!https?:|#|mailto:)([^)\s]+)\)(?!\{#fig:)", lambda m: f"]({REPO}{m.group(1)})", md)

    body, _, appendix = md.partition("<!-- REFERENCES -->")
    return body, appendix


def pandoc(md: str) -> str:
    tex = subprocess.run(
        ["pandoc", "-f", "markdown-auto_identifiers+raw_tex+tex_math_dollars", "-t", "latex", "--natbib",
         "--shift-heading-level-by=-1", "--wrap=none", "--syntax-highlighting=none"],
        input=md, capture_output=True, text=True, check=True).stdout
    # pandoc 3 wraps images in \pandocbounded{...}; figures here are full-width plots.
    tex = re.sub(r"\\pandocbounded\{\\includegraphics\[[^\]]*\]\{([^}]+)\}\}",
                 r"\\includegraphics[max width=\\linewidth]{\1}", tex)   # drawn at print size: natural size keeps fonts equal
    # "§9^{§9}" (a section named in the text, then the same section mark) -> "§9"
    tex = re.sub(r"\\secref\{([^}]*)\}\\textsuperscript\{\\secref\{\1\}\}", r"\\secref{\1}", tex)
    # adjacent section marks share one superscript: ^{4.3}^{4.6} -> ^{4.3, 4.6}
    tex = re.sub(r"(\\secref\{[^}]*\})\}\\textsuperscript\{", r"\1,\\,", tex)
    # long display equations written as "a,\qquad b" go on separate lines
    tex = re.sub(r"\\\[((?:(?!\\\]).)*?\\qquad(?:(?!\\\]).)*?)\\\]",
                 lambda m: "\\begin{gather*}" + re.sub(r",?\\qquad\s*", r",\\\\ ", m.group(1)) + "\\end{gather*}",
                 tex, flags=re.S)
    tex = tex.replace(r"\begin{figure}", r"\begin{figure}[tbp]")
    tex = tex.replace(r"\begin{figure}[tbp][tbp]", r"\begin{figure}[tbp]")
    tex = re.sub(r"\\begin\{longtable\}\[\]\{(@\{\}.*?@\{\})\}\n\\caption\{(.*?)\}\\tabularnewline\n(.*?)\\end\{longtable\}",
                 captioned, tex, flags=re.S)
    return re.sub(r"\{\\def\\LTcaptype\{none\}[^\n]*\n\\begin\{longtable\}\[\]\{(@\{\}.*?@\{\})\}\n(.*?)\\end\{longtable\}\n\}",
                  tabular, tex, flags=re.S)


def _table_style(head: str, spec: str) -> tuple[str, str]:
    """Allow first-word hyphenation in narrow p{} columns and tighten font/padding on wide tables."""
    ncols = head.split(r"\\")[0].count("&") + 1
    spec = spec.replace(r"\arraybackslash}", r"\arraybackslash\hspace{0pt}}")
    if ncols >= 8:
        return r"\scriptsize\setlength{\tabcolsep}{3pt}", spec
    if ncols == 7:
        return r"\footnotesize\setlength{\tabcolsep}{4pt}", spec
    return r"\footnotesize", spec


def captioned(m: re.Match) -> str:
    """A captioned pandoc longtable -> a numbered table float (caption above, as journals set it)."""
    spec, cap, inner = m.groups()
    parts = re.match(r"\\toprule\\noalign\{\}\n(.*?)\\midrule\\noalign\{\}\n\\endfirsthead\n.*?\\endhead\n"
                     r"\\bottomrule\\noalign\{\}\n\\endlastfoot\n(.*)", inner, flags=re.S)
    if not parts:
        return m.group(0)
    head, rows = parts.groups()
    style, spec = _table_style(head, spec)
    rows = re.sub(r"(^|& )\\citep\{([^}]+)\}(?=\s*(?:&|\\\\))", r"\1\\citeplain{\2}", rows, flags=re.M)
    return (f"\\begin{{table}}[tbp]{style}\\renewcommand{{\\arraystretch}}{{1.15}}\n"
            f"\\caption{{{cap}}}\n\\begin{{tabular}}{{{spec}}}\n\\toprule\n{head}\\midrule\n{rows}\\bottomrule\n"
            "\\end{tabular}\n\\end{table}\n")


def tabular(m: re.Match) -> str:
    """Pandoc's uncaptioned longtable -> a tabular that stays in one piece. These tables fit on a page, and
    longtable ignores a figure floated to the top of its page, which overfills that page (by 225pt on one).
    A cell holding only citations prints them as full-size numbers rather than a lone superscript."""
    spec, inner = m.group(1), m.group(2)
    parts = re.match(r"\\toprule\\noalign\{\}\n(.*?)\\midrule\\noalign\{\}\n\\endhead\n"
                     r"\\bottomrule\\noalign\{\}\n\\endlastfoot\n(.*)", inner, flags=re.S)
    if not parts:
        return m.group(0)
    head, rows = parts.groups()
    style, spec = _table_style(head, spec)
    rows = re.sub(r"(^|& )\\citep\{([^}]+)\}(?=\s*(?:&|\\\\))", r"\1\\citeplain{\2}", rows, flags=re.M)
    return (f"\\par\\medskip\\noindent\\begin{{minipage}}{{\\linewidth}}{style}\\renewcommand{{\\arraystretch}}{{1.15}}\n"
            f"\\begin{{tabular}}{{{spec}}}\n\\toprule\n{head}\\midrule\n{rows}\\bottomrule\n"
            "\\end{tabular}\\end{minipage}\\par\\medskip\n")


def unicode_map(*texts: str) -> str:
    chars = sorted({c for t in texts for c in t if ord(c) > 127})
    unknown = [c for c in chars if c not in UNICODE]
    if unknown:
        raise SystemExit("add pdfLaTeX forms to UNICODE for: " + " ".join(f"{c} (U+{ord(c):04X})" for c in unknown))
    lines = ["% Generated by paper/build_tex.py: pdfLaTeX forms of the non-ASCII characters in the report."]
    for c in chars:
        if c not in "éöüèáóñç":  # inputenc already handles Latin-1 letters
            lines.append(f"\\DeclareUnicodeCharacter{{{ord(c):04X}}}{{{UNICODE[c]}}}")
    return "\n".join(lines) + "\n"


def main() -> None:
    if "--manuscript" in sys.argv:
        return manuscript()
    md, used = cite_keys(fill())
    body_md, app_md = prepare(md)
    body, appendix = pandoc(body_md), pandoc(app_md)
    OUT.mkdir(exist_ok=True)
    (OUT / "body.tex").write_text(body)
    (OUT / "appendix.tex").write_text(appendix)
    (OUT / "unicode.tex").write_text(unicode_map(body, appendix))
    write_clean_keys()
    write_pending()
    write_version()
    print(f"paper/generated: body {len(body_md.split()):,} words, {len(used)} cited references")



def manuscript() -> None:
    """The journal-length paper: report/MANUSCRIPT.src.md -> generated/manuscript_body.tex (the full report is its
    supplement)."""
    md, used = cite_keys(fill(ROOT / "report" / "MANUSCRIPT.src.md"))
    body_md, _ = prepare(md)
    body = pandoc(body_md)
    # numbering is off (secnumdepth 0), so plain sections: starred ones confuse PDF bookmarks
    body = re.sub(r"\\((?:sub)*section)\*\{", r"\\\1{", body)
    body = re.sub(r"\\addcontentsline\{toc\}\{(?:sub)*section\}\{[^\n]*\}\n?", "", body)
    OUT.mkdir(exist_ok=True)
    (OUT / "manuscript_body.tex").write_text(body)
    (OUT / "unicode_ms.tex").write_text(unicode_map(body))
    write_clean_keys()
    write_pending()
    write_version()
    words = len(re.sub(r"(?s)^.*?## Introduction", "", body_md).split("## References")[0].split())
    print(f"paper/generated: manuscript {words:,} words from the Introduction on, {len(used)} cited references")


if __name__ == "__main__":
    main()
