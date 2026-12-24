PY := ../.venv/bin/python
LATEX := latexmk -pdf -interaction=nonstopmode -outdir=build

.PHONY: all pdf manuscript supplement tex refs figures clean

all: pdf manuscript supplement

pdf: tex          ## build/main.pdf: the full technical report
	$(LATEX) main.tex

manuscript:       ## build/manuscript.pdf: the journal-length paper (from report/MANUSCRIPT.src.md)
	$(PY) build_tex.py --manuscript
	$(LATEX) manuscript.tex

supplement: tex   ## build/supplement.pdf: the technical report titled as the manuscript's Supplementary Appendix
	$(LATEX) supplement.tex

tex:              ## regenerate generated/*.tex from report/REPORT.src.md and the model outputs
	$(PY) build_tex.py

figures:          ## redraw figures/ (pdf, svg, png) from the last model run
	$(PY) ../tools/make_figures.py

refs:             ## push new model/references.py entries into Zotero (Zotero must be running)
	$(PY) ../tools/zotero_sync.py

clean:
	latexmk -C -outdir=build main.tex manuscript.tex supplement.tex && rm -rf build
