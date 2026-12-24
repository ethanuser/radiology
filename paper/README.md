# LaTeX manuscript

`make -C paper` builds three PDFs in `paper/build/`:

| PDF | Source | What it is |
|---|---|---|
| `manuscript.pdf` | `report/MANUSCRIPT.src.md` | journal-length paper (~3,100 words, 6 figures, 2 tables) |
| `supplement.pdf` | `report/REPORT.src.md` | the full technical report, titled as the manuscript's Supplementary Appendix |
| `main.pdf` | `report/REPORT.src.md` | the same technical report under its own title |

`make -C paper manuscript`, `supplement` or `pdf` builds one; `make -C paper figures` redraws the figures.

```
preamble.tex       shared packages, link colours, back-references and cross-reference macros
main.tex           technical report: front matter, contents, bibliography, appendix
supplement.tex     main.tex with the Supplementary Appendix title
manuscript.tex     journal-length paper
build_tex.py       report sources + model outputs -> generated/*.tex (--manuscript for the paper)
model_diagram.tex  TikZ version of the report's model-structure flowchart
radiology.bst      unsrtnat, plus website names and DOIs for @misc entries
references.bib     AUTO-EXPORTED by Zotero Better BibTeX (do not hand-edit)
generated/         written by build_tex.py (do not hand-edit)
```

**Edit the text in `report/REPORT.src.md`**, not in `generated/`. Every number is filled in from `outputs/` when the
paper is built, as for `REPORT.md`.

**Links** follow the biomaterials review and the 4D-vessel preprint: sections and figures are red links
(`\secref{4.3}`, `\figref{fig:13}`), each figure caption ends with a link back to the page where the figure is first
mentioned, citations, DOIs and URLs are light blue, and each reference ends with the pages that cite it.
`\fasttrue` in `main.tex` drops the back-references for a faster compile.

**References.** Zotero is the source for the paper's bibliography: collection "Radiology Workforce Forecast"
(My Library) has a Better BibTeX auto-export to `paper/references.bib` (URLs exported in the `url` field).
`model/references.py` stays the source for the website and `REPORT.md`. To cite something new, add it to
`model/references.py`, cite it as `[@key]` in the report source, then run `make -C paper refs` with Zotero open;
the entry is copied into the collection and appears in the auto-exported `.bib`. Until then the build takes the entry from
`model/references.py` (`generated/pending.bib`) and says so. Better BibTeX assigns its own keys
(`christensenProjectedUSImaging2025`); `build_tex.py` matches them to `references.py` keys by DOI, then URL, then title.
Keys with characters LaTeX cannot take (an `&` from an organization name) are copied to
`generated/clean_keys.bib` under a cleaned key.

**Manuscript.** `report/MANUSCRIPT.src.md` uses the same `{{ … }}` placeholders and `[@key]` citations as the report,
so every number follows the model. It cites the report as "Supplement §N". Its two tables come from `key_table()` and
`career_table()` in `build_tex.py`, and qualitative claims that depend on results (such as which assumptions drive the
forecast) are computed too (`top_drivers()`, `stage()`). A caption written as `Table: Table N. …` becomes a numbered
table with a red `Table N` link and a back-link; figures work as in the report.

**Figures.** `model/plots.py` draws every figure at its printed size (6.5 in wide) in one style: transparent background,
no in-plot titles (captions carry them), panel letters, lines labelled at their ends with labels kept apart, and legends
outside the plotting area. Each is saved as `.pdf` (used by the paper, at natural size so text is the same size in every
figure), `.svg` (website) and `.png` (README). `tools/make_figures.py` redraws them from the last model run in a few
seconds; `run_model.py` redraws them as part of a full run.
