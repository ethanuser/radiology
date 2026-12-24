"""Static figures for the report and paper (matplotlib).

One house style for every figure, set by the constants and rcParams below:

* Every figure is drawn at its printed size: 6.5 in wide (the paper's text width), so fonts are the same size in
  every figure. The paper places them at natural size; the website scales the SVGs.
* Transparent background, no titles inside the plot (the caption carries them), bold panel letters A, B, ...
* Lines are labelled at their ends where possible; legends sit outside the plotting area, so nothing is drawn
  over data. End labels are spread apart so they never overlap.
* Each figure is written three ways: .pdf (paper, vector), .svg (website, vector), .png (README and fallbacks).
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches  # noqa: E402,F401
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.transforms as mtransforms  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

from .analysis import OVERSUPPLY, yi  # noqa: E402
from .params import REGIME_NAMES, TASK_LABELS  # noqa: E402
from .simulate import YEARS  # noqa: E402

# Palette (validated categorical order; see dataviz reference palette)
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED = (
    "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#4a3aa7", "#e34948")
RAMP = ["#86b6ef", "#3987e5", "#1c5cab", "#0d366b"]  # ordinal blue (stall -> transformative)
INK, INK2, MUTED, GRID, AXIS, BAND = "#1a1a1a", "#55534e", "#8a8882", "#e6e5df", "#b9b8ae", "#f3f2ee"

WIDTH = 6.5          # inches: the paper's text width
FS, FS_SMALL, FS_LETTER = 8.5, 7.5, 11

plt.rcParams.update({
    "font.family": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
    "font.size": FS, "axes.labelsize": FS, "xtick.labelsize": FS_SMALL + 0.5, "ytick.labelsize": FS_SMALL + 0.5,
    "legend.fontsize": FS_SMALL + 0.5, "axes.titlesize": FS,
    "axes.edgecolor": AXIS, "axes.linewidth": 0.8, "axes.labelcolor": INK, "text.color": INK,
    "xtick.color": INK2, "ytick.color": INK2, "xtick.major.size": 3, "ytick.major.size": 3,
    "xtick.major.width": 0.8, "ytick.major.width": 0.8,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
    "figure.facecolor": "none", "axes.facecolor": "none", "savefig.facecolor": "none", "savefig.transparent": True,
    "legend.frameon": False, "legend.handlelength": 1.6, "legend.columnspacing": 1.4, "legend.borderaxespad": 0.2,
    "lines.linewidth": 1.8, "lines.solid_capstyle": "round",
    "figure.dpi": 110, "savefig.dpi": 220, "figure.constrained_layout.use": True,
    "figure.constrained_layout.h_pad": 0.04, "figure.constrained_layout.w_pad": 0.04,
    "pdf.fonttype": 42, "svg.fonttype": "none",
})

MED_SCHOOL = (2033, 2038)  # when today's medical students enter practice


# ----------------------------------------------------------------------------------------------- helpers
def _fig(h, ncols=1, **kw):
    return plt.subplots(1, ncols, figsize=(WIDTH, h), **kw)


def _fan(ax, arr, color, alpha_outer=0.13, alpha_inner=0.25, label=None):
    q = np.percentile(arr, [10, 25, 50, 75, 90], axis=0)
    ax.fill_between(YEARS, q[0], q[4], color=color, alpha=alpha_outer, lw=0)
    ax.fill_between(YEARS, q[1], q[3], color=color, alpha=alpha_inner, lw=0)
    ax.plot(YEARS, q[2], color=color, label=label)
    return q


def _years(ax, lo=2026, hi=2066):
    ax.set_xlim(lo, hi)
    ax.set_xticks(range(lo + 4 if lo % 10 else lo, hi + 1, 10))


def _mark(ax, label=True):
    """Shade the years today's medical students enter practice; the label sits above the axes, off the data."""
    ax.axvspan(*MED_SCHOOL, color=BAND, lw=0, zorder=0)
    if label:
        tr = mtransforms.blended_transform_factory(ax.transData, ax.transAxes)
        ax.text(sum(MED_SCHOOL) / 2, 1.015, "today's medical students\nenter practice", transform=tr, ha="center",
                va="bottom", fontsize=FS_SMALL, color=INK2, linespacing=1.1)


def _letter(ax, s):
    ax.text(-0.01, 1.02, s, transform=ax.transAxes, ha="right", va="bottom", fontsize=FS_LETTER, fontweight="bold")


def _end_labels(ax, items, x=None, gap=0.075, pad=0.6):
    """Label lines at their right end. items: (y, text, color). Labels are pushed apart to at least `gap` of the
    axis height so they never overlap, and drawn just outside the plotting area."""
    lo, hi = ax.get_ylim()
    g = gap * (hi - lo)
    items = sorted(items, key=lambda t: t[0])
    ys = [min(max(t[0], lo + g / 2), hi - g / 2) for t in items]
    for _ in range(200):  # relax: push neighbours apart until every gap is wide enough
        moved = False
        for i in range(1, len(ys)):
            if ys[i] - ys[i - 1] < g:
                mid, d = (ys[i] + ys[i - 1]) / 2, g / 2 + 1e-9
                ys[i - 1], ys[i] = mid - d, mid + d
                moved = True
        if not moved:
            break
    x = (ax.get_xlim()[1] if x is None else x) + pad
    for (y0, text, color), y in zip(items, ys):
        ax.text(x, y, text, va="center", ha="left", fontsize=FS_SMALL + 0.5, color=color, clip_on=False)


def _legend_below(ax_or_fig, handles=None, ncol=2, y=-0.14, **kw):
    target = ax_or_fig
    if isinstance(target, plt.Figure):
        return target.legend(handles=handles, loc="outside lower center", ncol=ncol, **kw)
    return target.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, y), ncol=ncol, **kw)


def _save(fig, out: Path, name: str, pad=0.03):
    for ext in ("pdf", "svg", "png"):
        fig.savefig(out / f"{name}.{ext}", bbox_inches="tight", pad_inches=pad)
    plt.close(fig)


# ----------------------------------------------------------------------------------------------- figures
def fig_demand_supply(o, out):
    fig, ax = _fig(3.3)
    qd = _fan(ax, o["D"], BLUE)
    qs = np.percentile(o["Sd"], [10, 25, 50, 75, 90], axis=0)   # supply: line and dashed 80% range, so the two
    for k in (0, 4):                                           # bands do not blend into a third colour
        ax.plot(YEARS, qs[k], color=ORANGE, lw=0.9, ls=(0, (3, 2)))
    ax.plot(YEARS, qs[2], color=ORANGE)
    ax.axhline(1, color=AXIS, lw=0.8, zorder=1)
    ax.set_ylabel("FTEs (2026 demand = 1)")
    _years(ax)
    _mark(ax)
    _end_labels(ax, [(qd[2][-1], f"Demand {qd[2][-1]:.2f}", BLUE), (qs[2][-1], f"Supply {qs[2][-1]:.2f}", ORANGE)])
    _save(fig, out, "fig01_demand_supply")


def fig_ratio(o, out):
    fig, ax = _fig(3.1)
    q = _fan(ax, o["R"], VIOLET)
    ax.axhline(1.0, color=INK2, lw=0.8)
    ax.axhline(OVERSUPPLY, color=RED, lw=0.8, ls=(0, (4, 2)))
    ax.set_ylim(0.6, 1.8)
    _years(ax)
    ax.set_ylabel("Supply ÷ demand")
    _mark(ax)
    _end_labels(ax, [(1.0, "1.00 balance", INK2), (OVERSUPPLY, f"{OVERSUPPLY:.2f} oversupply", RED),
                     (q[2][-1], f"median {q[2][-1]:.2f}", VIOLET)], gap=0.07)
    _save(fig, out, "fig02_ratio")


def fig_ai(o, out):
    import warnings
    warnings.filterwarnings("ignore", message="All-NaN slice")
    fig, axes = _fig(2.7, ncols=2)
    _fan(axes[0], o["P"], BLUE)
    axes[0].set_ylabel("AI productivity multiplier\n(work per radiologist-hour, 2026 = 1)")
    axes[0].set_ylim(0.9, 4.5)
    _fan(axes[1], o["auto"] * 100, AQUA)
    axes[1].set_ylabel("AI-first or autonomous reads\n(% of interpretive work)")
    axes[1].set_ylim(0, 100)
    for ax, s in zip(axes, "AB"):
        _years(ax)
        ax.set_xticks([2030, 2040, 2050, 2060])
        _mark(ax, label=False)
        _letter(ax, s)
    _save(fig, out, "fig03_ai")


def fig_probs(probs, out):
    fig, ax = _fig(3.4)
    series = [("p_work_below_today_pre", "Workload below 2026 level (before the market adjustment)", BLUE),
              ("p_oversupply", "Meaningful oversupply (supply ÷ demand > 1.10)", ORANGE),
              ("p_demand_below_80", "Demand below 80% of 2026", AQUA),
              ("p_demand_below_50", "Demand below 50% of 2026", YELLOW)]
    for key, label, c in series:
        ax.plot(probs["year"], probs[key] * 100, color=c, label=label)
    ax.set_ylabel("Probability (% of simulated futures)")
    ax.set_ylim(0, 50)
    _years(ax)
    _mark(ax)
    _end_labels(ax, [(probs[k].iloc[-1] * 100, f"{probs[k].iloc[-1] * 100:.0f}%", c) for k, _, c in series], gap=0.06)
    _legend_below(ax, ncol=2, y=-0.1)
    _save(fig, out, "fig04_probabilities")


def fig_jevons(o, out):
    fig, axes = _fig(3.9, ncols=2, gridspec_kw={"width_ratios": [1.45, 1]})
    ax = axes[0]
    ch = o["channels"]
    names = list(ch)
    colors = [BLUE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, ORANGE, RED]
    pos_names = [n for n in names if ch[n].mean() >= 0]
    neg_names = [n for n in names if ch[n].mean() < 0]
    ax.stackplot(YEARS, np.vstack([ch[n].mean(0) for n in pos_names]),
                 colors=[colors[names.index(n)] for n in pos_names], alpha=0.85, edgecolor="white", linewidth=0.5)
    ax.stackplot(YEARS, np.vstack([ch[n].mean(0) for n in neg_names]),
                 colors=[colors[names.index(n)] for n in neg_names], alpha=0.85, edgecolor="white", linewidth=0.5)
    ax.plot(YEARS, o["L"].mean(0), color=INK, lw=1.8)
    ax.plot(YEARS, o["I"].mean(0), color=INK, lw=1.3, ls=(0, (1, 1.5)))
    ax.axhline(0, color=AXIS, lw=0.8)
    _years(ax)
    ax.set_xticks([2030, 2040, 2050, 2060])
    ax.set_ylabel("FTE demand, share of 2026 level (mean)")
    _letter(ax, "A")
    ax = axes[1]
    yrs = [2030, 2035, 2045, 2055, 2066]
    data = [np.clip(o["offset"][:, yi(y)][np.isfinite(o["offset"][:, yi(y)])], -0.5, 2.0) for y in yrs]
    bp = ax.boxplot(data, positions=range(len(yrs)), widths=0.5, whis=(10, 90), showfliers=False, patch_artist=True,
                    medianprops=dict(color=INK, lw=1.4), whiskerprops=dict(color=BLUE, lw=0.9),
                    capprops=dict(color=BLUE, lw=0.9))
    for b in bp["boxes"]:
        b.set_facecolor("#d6e6fa")
        b.set_edgecolor(BLUE)
        b.set_linewidth(0.9)
    ax.axhline(1, color=RED, lw=0.8, ls=(0, (4, 2)))
    ax.text(len(yrs) - 0.55, 1.04, "Jevons threshold", fontsize=FS_SMALL, ha="right", va="bottom", color=RED)
    ax.set_xticks(range(len(yrs)), [f"{y}\n{o['jevons'][:, yi(y)].mean() * 100:.0f}%" for y in yrs])
    ax.set_xlabel("Year, and probability of a true Jevons paradox", fontsize=FS_SMALL + 0.5)
    ax.set_ylim(-0.5, 1.6)
    ax.set_ylabel("Induced demand ÷ labor saved")
    _letter(ax, "B")
    handles = [Patch(color=colors[names.index(n)], alpha=0.85, label=n) for n in pos_names + neg_names] + [
        Line2D([], [], color=INK, lw=1.8, label="Labor saved by AI productivity"),
        Line2D([], [], color=INK, lw=1.3, ls=(0, (1, 1.5)), label="Net induced demand"),
        Patch(facecolor="#d6e6fa", edgecolor=BLUE, label="Offset ratio: box 25–75%, whiskers 10–90%")]
    _legend_below(fig, handles=handles, ncol=3)
    _save(fig, out, "fig05_jevons")


def fig_tornado(tor, out, metric="D2045_p50", title="Median FTE demand in 2045", fname="fig06_tornado"):
    df = tor[tor[f"{metric}_swing"] > 1e-6].sort_values(f"{metric}_swing", ascending=True)
    fig, ax = _fig(0.75 + 0.24 * len(df))
    base = df[f"{metric}_base"].iloc[0]
    for k, (_, r) in enumerate(df.iterrows()):
        lo, hi = r[f"{metric}_low"], r[f"{metric}_high"]
        a = 0.95 if r["focus"] else 0.5
        ax.barh(k, lo - base, left=base, color=BLUE, height=0.62, alpha=a, lw=0)
        ax.barh(k, hi - base, left=base, color=ORANGE, height=0.62, alpha=a, lw=0)
    ax.axvline(base, color=INK, lw=0.9)
    ax.set_yticks(range(len(df)), list(df["group"]))
    for lab, f in zip(ax.get_yticklabels(), df["focus"]):
        lab.set_fontweight("bold" if f else "normal")
        lab.set_color(INK if f else INK2)
    ax.set_ylim(-0.6, len(df) - 0.4)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.set_xlabel(title)
    _legend_below(fig, handles=[Patch(color=BLUE, label="Group at its 10th percentile"),
                                Patch(color=ORANGE, label="Group at its 90th percentile")], ncol=2)
    _save(fig, out, fname)


def fig_eta2(eta, out, top=18, fname="fig07_eta2", title=None):
    cols = ["Demand 2035", "Demand 2045", "Demand 2055", "Supply/demand 2035", "Supply/demand 2045", "Supply/demand 2055"]
    df = eta.head(top)
    fig, ax = _fig(0.9 + 0.25 * len(df))
    mat = df[cols].values
    im = ax.imshow(mat, cmap=matplotlib.colors.LinearSegmentedColormap.from_list(
        "b", ["#f7f7f4", "#86b6ef", "#2a78d6", "#0d366b"]), vmin=0, vmax=0.6, aspect="auto")
    ax.set_xticks(range(len(cols)), [c.replace("Supply/demand ", "S ÷ D\n").replace("Demand ", "Demand\n") for c in cols])
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(df)), [f"{l}  [{e}]" for e, l in zip(df["evidence"], df["short"])])
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            ax.text(j, i, f"{mat[i, j]:.2f}", ha="center", va="center", fontsize=FS_SMALL,
                    color="white" if mat[i, j] > 0.3 else INK)
    ax.grid(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.02)
    cb.set_label("η² (share of output variance)")
    cb.outline.set_visible(False)
    _save(fig, out, fname)


def fig_composition(o, out):
    comp = o["composition"]
    keys = ["interp", "draft", "consult", "admin", "proc", "oversight", "newtasks"]
    labels = [TASK_LABELS.get(k, "New radiologist tasks") for k in keys]
    colors = [BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET]
    fig, ax = _fig(3.0)
    data = np.vstack([comp[k].mean(0) * 100 for k in keys])
    ax.stackplot(YEARS, data, colors=colors, edgecolor="white", linewidth=0.6, alpha=0.9)
    _years(ax)
    ax.set_ylim(0, 100)
    ax.grid(False)
    ax.set_ylabel("% of radiologist working time (mean)")
    # label each band at its right end, at the band's centre
    tops = np.cumsum(data[:, -1])
    mids = tops - data[:, -1] / 2
    _end_labels(ax, [(m, lab, c) for m, lab, c in zip(mids, labels, colors)], gap=0.075)
    _save(fig, out, "fig08_composition")


def fig_baseline(o, out):
    fig, ax = _fig(3.2)
    handles = []
    for key, label, c in (("B", "Total, no new AI (median, 50% and 80% ranges)", BLUE), ("B_dem", "Demographics", ORANGE),
                          ("B_util", "Per-capita utilization", AQUA), ("B_cmplx", "Work per exam", YELLOW)):
        if key == "B":
            _fan(ax, o[key], c)
        else:
            ax.plot(YEARS, np.median(o[key], 0), color=c)
        handles.append(Line2D([], [], color=c, label=label))
    ax.axhline(1, color=AXIS, lw=0.8)
    # Christensen et al: +16.9% to +26.9% (2023-2055, by modality) from population growth + aging alone,
    # rescaled to the 2026-2055 window (29 of 32 years, log-linear).
    lo, hi = np.exp(np.log(1.169) * 29 / 32), np.exp(np.log(1.269) * 29 / 32)
    ax.errorbar([2055], [(lo + hi) / 2], yerr=[[(hi - lo) / 2], [(hi - lo) / 2]], fmt="o", color=INK, ms=4,
                capsize=3, lw=1, zorder=4)
    handles.append(Line2D([], [], color=INK, marker="o", ms=4, lw=1,
                          label="Christensen et al, demographics only (rescaled to 2026–55)"))
    _years(ax)
    ax.set_ylabel("Workload index (2026 = 1)")
    _legend_below(ax, handles=handles, ncol=2, y=-0.1)
    _save(fig, out, "fig09_baseline")


def fig_pipeline(o, out):
    st = o["stages"]  # n, tier, stage
    stage_names = ["Technically capable", "Clinically validated", "FDA authorized", "Paid and liability accepted",
                   "50% of eventual adoption"]
    tiers = ["Tier 1: normal screens\nand radiographs", "Tier 2: all radiographs\nand screening",
             "Tier 3: complex CT/MR", "Tier 4: hardest\nresidual work"]
    colors = [BLUE, ORANGE, AQUA, YELLOW, VIOLET]
    fig, ax = _fig(3.5)
    for j in range(4):
        for k in range(5):
            q10, q50, q90 = np.percentile(st[:, j, k], [10, 50, 90])
            yy = j + (k - 2) * 0.15
            ax.plot([q10, q90], [yy, yy], color=colors[k], lw=1.6, alpha=0.55, solid_capstyle="butt")
            ax.plot(q50, yy, "o", color=colors[k], ms=4.5, mec="white", mew=0.8)
    ax.set_yticks(range(4), tiers)
    ax.tick_params(axis="y", length=0)
    ax.invert_yaxis()
    ax.set_xlim(2022, 2090)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.axvline(2066, color=INK2, lw=0.8, ls=(0, (4, 2)))
    tr = mtransforms.blended_transform_factory(ax.transData, ax.transAxes)
    ax.text(2066, 1.015, "forecast horizon", transform=tr, ha="center", va="bottom", fontsize=FS_SMALL, color=INK2)
    ax.set_xlabel("Year (dot: median; line: 10th–90th percentile)")
    _legend_below(ax, handles=[Line2D([], [], color=c, marker="o", ms=4.5, lw=1.6, label=n)
                               for c, n in zip(colors, stage_names)], ncol=3, y=-0.2)
    _save(fig, out, "fig10_pipeline")


def fig_regimes(o, out):
    fig, ax = _fig(3.2)
    items = []
    from .fmt import largest_remainder
    w = largest_remainder([(o["regime"] == r).mean() for r in range(len(REGIME_NAMES))])
    for r, name in enumerate(REGIME_NAMES):
        m = o["regime"] == r
        med = np.median(o["D"][m], 0)
        ax.plot(YEARS, med, color=RAMP[r])
        items.append((med[-1], f"{name} ({w[r]}%)", RAMP[r]))
    sup = np.median(o["Sd"], 0)
    ax.plot(YEARS, sup, color=ORANGE, lw=1.3, ls=(0, (4, 2)))
    items.append((sup[-1], "Supply (all)", ORANGE))
    ax.axhline(1, color=AXIS, lw=0.8)
    _years(ax)
    ax.set_ylabel("Median FTE demand (2026 = 1)")
    _mark(ax)
    _end_labels(ax, items, gap=0.065)
    _save(fig, out, "fig11_regimes", pad=0.12)  # room beyond the longest end label


def fig_evidence(ev, out):
    df = ev[(ev["metric"] == "D") & (ev["n_params"] > 0)]
    fig, ax = _fig(2.7)
    grades = [g for g in ["Empirical", "Anchored", "Subjective"] if g in set(df["grade"])]
    yrs = [2035, 2045, 2055]
    w = 0.26
    for k, y in enumerate(yrs):
        vals = [df[(df["grade"] == g) & (df["year"] == y)]["shrink"].iloc[0] * 100 for g in grades]
        ax.bar(np.arange(len(grades)) + (k - 1) * w, vals, width=w - 0.04, color=RAMP[k + 1], label=str(y))
    ax.axhline(0, color=INK2, lw=0.8)
    ax.set_xticks(range(len(grades)), [f"{g} parameters pinned\n({int(df[df['grade'] == g]['n_params'].iloc[0])} parameters)"
                                       for g in grades])
    ax.tick_params(axis="x", length=0)
    ax.set_ylabel("Narrowing of the 80% demand\ninterval (%)")
    ax.legend(title="Year", ncol=3, loc="upper left", bbox_to_anchor=(0, 1.12), title_fontsize=FS_SMALL + 0.5,
              alignment="left")
    _save(fig, out, "fig12_evidence")


def make_all(s, o, probs, tor, eta, ev, out: Path, eta_ntai=None):
    out.mkdir(parents=True, exist_ok=True)
    fig_demand_supply(o, out)
    fig_ratio(o, out)
    fig_ai(o, out)
    fig_probs(probs, out)
    fig_jevons(o, out)
    fig_tornado(tor, out)
    fig_tornado(tor, out, metric="pOver2045", title="P(meaningful oversupply) in 2045", fname="fig06b_tornado_oversupply")
    fig_eta2(eta, out)
    if eta_ntai is not None:
        fig_eta2(eta_ntai, out, fname="fig07b_eta2_excluding_transformative")
    fig_composition(o, out)
    fig_baseline(o, out)
    fig_pipeline(o, out)
    fig_regimes(o, out)
    fig_evidence(ev, out)


def fig_backtest(bt, out: Path):
    """Hindcast from 2016: forecast intervals for 2025 versus what happened (three automation-exposed occupations)."""
    occ = bt["occupations"]
    fig, ax = _fig(2.6)
    for k, r in enumerate(occ):
        q = r["q"]
        ax.plot([q["p10"], q["p90"]], [k, k], color=BLUE, lw=5, alpha=0.22, solid_capstyle="butt")
        ax.plot([q["p25"], q["p75"]], [k, k], color=BLUE, lw=5, alpha=0.5, solid_capstyle="butt")
        ax.plot(q["p50"], k, "o", color=BLUE, ms=5.5, mec="white", mew=0.8)
        ax.plot(r["bls"], k - 0.28, "s", color=ORANGE, ms=5, mec="white", mew=0.6)
        ax.plot(r["trend"], k + 0.28, "^", color=AQUA, ms=5.5, mec="white", mew=0.6)
        ax.plot(r["combo"], k - 0.28, "X", color=VIOLET, ms=5.5, mec="white", mew=0.6)
        ax.plot(r["actual"], k, "D", color=INK, ms=5, mec="white", mew=0.8, zorder=4)
    ax.axvline(1, color=AXIS, lw=0.8)
    ax.set_yticks(range(len(occ)), [r["label"] for r in occ])
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(len(occ) - 0.45, -0.55)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.set_xlabel("Employment in 2025 relative to 2016 (1 = unchanged)")
    handles = [Line2D([], [], color=BLUE, marker="o", ms=5.5, lw=5, alpha=0.5, label="Structured model: median, 50% and 80%"),
               Line2D([], [], color=ORANGE, marker="s", ms=5, lw=0, label="BLS 2016–26 projection"),
               Line2D([], [], color=AQUA, marker="^", ms=5.5, lw=0, label="Prior-decade trend"),
               Line2D([], [], color=VIOLET, marker="X", ms=5.5, lw=0, label="BLS + trend average, no AI layer"),
               Line2D([], [], color=INK, marker="D", ms=5, lw=0, label="Actual (2025)")]
    _legend_below(ax, handles=handles, ncol=3, y=-0.3)
    _save(fig, out, "fig13_backtest")


def fig_history(m, out: Path):
    """Radiology 1995-2026: supply ÷ demand fitted to measured indicators, and the rolling-origin backtest."""
    mn, n0 = m["main"], m["noadj"]
    yrs = np.array(mn["years"])
    fig, ax = _fig(3.4)
    handles = []
    for b, col, lab in ((n0["bands"], MUTED, "No market adjustment"), (mn["bands"], BLUE, "With market adjustment (the forecast's fit)")):
        ax.fill_between(yrs, b["p10"], b["p90"], color=col, alpha=0.18, lw=0)
        ax.plot(yrs, b["p50"], color=col)
        handles.append(Line2D([], [], color=col, lw=1.8, label=f"{lab}: median, 80% range"))
    marks = {"listings_per_seeker": ("o", INK), "desired_workload": ("D", ORANGE), "job_ads": ("s", AQUA),
             "hires_per_graduate": ("^", VIOLET), "relative_pay_growth": ("v", YELLOW)}
    for key, (mk, col) in marks.items():
        pts = [p_ for p_ in mn["points"] if p_["series"] == key]
        ax.scatter([p_["year"] for p_ in pts], [min(max(p_["R"], 0.78), 1.26) for p_ in pts], marker=mk, s=20, color=col,
                   edgecolor="white", lw=0.5, zorder=3)
        handles.append(Line2D([], [], color=col, marker=mk, ms=4.5, lw=0, label=m["series"][key]["label"]))
    ax.axhline(1, color=INK2, lw=0.8)
    ax.set_ylim(0.78, 1.26)
    ax.set_xlim(1994.5, 2026.5)
    ax.set_ylabel("Supply ÷ demand (below 1 = shortage)")
    _legend_below(ax, handles=handles, ncol=2, y=-0.1)
    _save(fig, out, "fig15_history")
    # rolling-origin backtest
    bt = m["backtest"]
    names = {"model": "Accounting + market adjustment", "noadj": "Accounting only", "persistence": "Persistence (no change)",
             "balanced": "Always balanced"}
    fig, ax = _fig(2.0)
    for k, (meth, lab) in enumerate(names.items()):
        v = bt["summary"][meth]
        ax.barh(k, v, color=BLUE if meth == "model" else MUTED, alpha=0.8 if meth == "model" else 0.45, height=0.6, lw=0)
        for t0 in bt["origins"]:
            ax.scatter(bt["by_origin"][str(t0)][meth], k, color=INK, s=10, zorder=3, lw=0)
        ax.text(-0.03, k, f"mean {v:.2f}", va="center", ha="right", fontsize=FS_SMALL, fontweight="bold",
                color="white" if meth == "model" else INK)
    ax.set_yticks(range(len(names)), list(names.values()))
    ax.tick_params(axis="y", length=0)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.axvline(0, color=INK2, lw=0.8)
    ax.set_xlabel("Mean log score of later measurements (higher is better); dots: each start year")
    _save(fig, out, "fig16_past_forecasts")


def fig_pay(lab, o, out: Path):
    """Pay relative to other physicians (history-calibrated readout) and the chance of a 2012-13-like job market."""
    fig, axes = _fig(2.9, ncols=2)
    ax = axes[0]
    q = lab["pay_q"]
    ax.fill_between(YEARS, q["p10"], q["p90"], color=BLUE, alpha=0.13, lw=0)
    ax.fill_between(YEARS, q["p25"], q["p75"], color=BLUE, alpha=0.25, lw=0)
    ax.plot(YEARS, q["p50"], color=BLUE)
    ax.axhline(1, color=AXIS, lw=0.8)
    ax.set_ylim(0, 2)
    ax.set_ylabel("Radiologist pay ÷ other physicians'\n(2026 = 1)")
    ax = axes[1]
    R = o["R"]
    ax.plot(YEARS, (R >= lab["r_2012"]).mean(0) * 100, color=ORANGE)
    ax.plot(YEARS, (R > OVERSUPPLY).mean(0) * 100, color=VIOLET)
    ax.set_ylim(0, 60)
    ax.set_ylabel("% of simulated futures")
    for a, s in zip(axes, "AB"):
        _years(a)
        a.set_xticks([2030, 2040, 2050, 2060])
        _letter(a, s)
    handles = [Patch(color=BLUE, alpha=0.4, label="A: pay ratio, median with 50% and 80% ranges"),
               Line2D([], [], color=ORANGE, label="B: job market at least as weak as 2012–13 (S ÷ D ≥ 1.05)"),
               Line2D([], [], color=VIOLET, label="B: meaningful oversupply (S ÷ D > 1.10)")]
    _legend_below(fig, handles=handles, ncol=1)
    _save(fig, out, "fig17_pay_hiring")


def fig_robustness(rb, out):
    """P(meaningful oversupply) under alternative prior sets and model structures."""
    rows = [(v["label"], v, "prior") for k, v in rb["priors"].items()] + \
           [(v["label"], v, "structure") for k, v in rb["structures"].items() if k != "base"]
    years = ["2035", "2045", "2055"]
    cols = [RAMP[1], RAMP[2], RAMP[3]]
    fig, ax = _fig(0.8 + 0.2 * len(rows))
    for i, (lab, v, kind) in enumerate(rows):
        ax.plot([v[y]["p_over"] * 100 for y in years], [i] * 3, color=AXIS, lw=0.8, zorder=1)
        for j, y in enumerate(years):
            ax.scatter(v[y]["p_over"] * 100, i, color=cols[j], s=18, marker="o" if kind == "prior" else "D", zorder=3, lw=0)
    ax.axhline(len(rb["priors"]) - 0.5, color=INK2, lw=0.8, ls=(0, (4, 2)))
    tr = mtransforms.blended_transform_factory(ax.transAxes, ax.transData)
    ax.text(1.0, len(rb["priors"]) - 0.62, "prior sets ●", transform=tr, ha="right", va="bottom", fontsize=FS_SMALL, color=INK2)
    ax.text(1.0, len(rb["priors"]) - 0.38, "model structures ◆", transform=tr, ha="right", va="top", fontsize=FS_SMALL, color=INK2)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(len(rows) - 0.4, -0.6)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.set_xlim(0, 100)
    ax.set_xlabel("P(meaningful oversupply), % of simulated futures")
    _legend_below(fig, handles=[Line2D([], [], color=c, marker="o", lw=0, ms=5, label=f"{y}") for c, y in zip(cols, years)],
                  ncol=3)
    _save(fig, out, "fig14_robustness")


def fig_claims(cl, out):
    """Medicare claims: radiologist work per person by modality, and how far reading really moved between specialties."""
    fig, (a, b) = _fig(2.9, 2, gridspec_kw=dict(width_ratios=[1.25, 1]))
    show = [("CT", BLUE, "CT"), ("MRI", ORANGE, "MRI"), ("Mammography", AQUA, "Mammography"), ("Radiography/fluoro", YELLOW, "Radiography")]
    mods = {m["modality"]: m for m in cl["modalities"]}
    tot = {int(k): v for k, v in cl["growth"]["index"].items()}
    ends = []
    for key, color, lab in show:
        ix = {int(k): v for k, v in mods[key]["index"].items()}
        a.plot(list(ix), list(ix.values()), color=color, lw=1.4)
        ends.append((ix[2025], lab, color))
    a.plot(list(tot), list(tot.values()), color=INK, lw=2.2)
    ends.append((tot[2025], "All imaging*", INK))
    ends.sort()
    at = []
    for y, lab, color in ends:  # labels at least 0.07 apart
        at.append(max(y, at[-1] + 0.07) if at else y)
        a.text(2025.3, at[-1], lab, va="center", fontsize=FS_SMALL, color=INK)
    a.axhline(1, color=AXIS, lw=0.8)
    a.set_xlim(2013, 2030.5)
    a.set_xticks([2013, 2017, 2021, 2025])
    a.set_ylabel("Radiologist work per beneficiary (2013 = 1)")
    _letter(a, "A")
    fits, meas = cl["fits"], cl["shift"]
    for j, (w, lab) in enumerate((("2010_2018", "Soft market\n2010–2018"), ("2018_2025", "Shortage\n2018–2025"))):
        for k, (kind, color) in enumerate((("main", RAMP[1]), ("speed", RAMP[3]))):
            q = [100 * v for v in fits[kind]["shift"][w]]
            b.plot([j + 0.12 + 0.16 * k] * 2, [q[0], q[2]], color=color, lw=3, solid_capstyle="butt")
            b.scatter(j + 0.12 + 0.16 * k, q[1], color=color, s=26, zorder=3, edgecolor="white", lw=0.8)
        b.plot([j - 0.12] * 2, [100 * meas[w]["code"], 100 * meas[w]["modality"]], color=ORANGE, lw=3, solid_capstyle="butt")
        b.scatter(j - 0.12, 100 * meas[w]["mean"], color=ORANGE, s=26, marker="D", zorder=3, edgecolor="white", lw=0.8)
    b.axhline(0, color=AXIS, lw=0.8)
    b.set_xlim(-0.5, 1.6)
    b.set_xticks([0.08, 1.08], ["Soft market\n2010–2018", "Shortage\n2018–2025"])
    b.set_ylabel("Work moved toward radiologists, %")
    _letter(b, "B")
    _legend_below(fig, handles=[Line2D([], [], color=ORANGE, marker="D", lw=3, ms=5, label="B: measured in Medicare claims"),
                                Line2D([], [], color=RAMP[1], marker="o", lw=3, ms=5, label="B: main fit"),
                                Line2D([], [], color=RAMP[3], marker="o", lw=3, ms=5, label="B: refitted to claims")], ncol=3)
    _save(fig, out, "fig18_claims")
