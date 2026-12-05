"""Slide graphics for the Milestone 3 deck.

Every number comes from Team_100_Milestone_3.ipynb: this script runs the notebook's code cells (charts switched
off) and draws simpler, one-idea versions of its charts for the slides. The takeaway lives in the slide title,
so each graphic carries only a grey what · where · when line and a source line.

    python make_graphics.py && python build_deck.py
"""
import json
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
NB = HERE.parent / "Team_100_Milestone_3.ipynb"
OUT = HERE / "figures"
OUT.mkdir(exist_ok=True)
W, H = 9.3, 3.55                      # inches: slide body between the title and the takeaway line


# ----------------------------------------------------------------------------- run the notebook's code
def run_notebook():
    cells = [c for c in json.loads(NB.read_text())["cells"] if c["cell_type"] == "code"]
    ns = {"display": lambda *a, **k: None}
    cwd = os.getcwd()
    os.chdir(NB.parent)                                   # the notebook finds the data relative to itself
    real_show = plt.show
    plt.show = lambda *a, **k: plt.close("all")
    try:
        for c in cells:
            exec("".join(c["source"]), ns)
    finally:
        plt.show = real_show
        os.chdir(cwd)
    return ns


N = run_notebook()
TERRA, NAVY = N["TERRACOTTA"], N["NAVY"]
INK, GREY, GRID, LIGHT = N["NEUTRAL"]["ink"], N["NEUTRAL"]["secondary"], N["NEUTRAL"]["grid"], N["NEUTRAL"]["shade"]
RC = N["REGION_COLOR"]
RN = {"TEX": "Texas (ERCOT)", "MIDA": "PJM"}
SRC = "Source: EIA-930 Hourly Electric Grid Monitor; team's cleaned region table; Team_100_Milestone_3.ipynb."


def setup():
    mpl.rcdefaults()
    for f in Path.home().joinpath("Library/Fonts").glob("GoogleSans-*.ttf"):
        mpl.font_manager.fontManager.addfont(str(f))
    mpl.rcParams.update({
        "font.family": ["Google Sans 18pt", "Arial", "DejaVu Sans"], "font.size": 11,
        "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#444444",
        "axes.linewidth": 0.5, "xtick.labelsize": 11, "ytick.labelsize": 11, "legend.frameon": False,
        "figure.facecolor": "white", "savefig.facecolor": "white", "figure.constrained_layout.use": True,
    })


def frame(fig, subtitle, source=SRC, top=0.50):
    h = fig.get_figheight()
    fig.text(0.005, 1 - 0.06 / h, subtitle, fontsize=11, color=GREY, va="top")
    fig.text(0.005, 0.04 / h, source, fontsize=8.5, color=GREY, va="bottom")
    fig.get_layout_engine().set(rect=(0, 0.26 / h, 1, 1 - top / h))


def base(ax, grid="y"):
    ax.spines["bottom"].set_linewidth(1.5)
    ax.spines["bottom"].set_color(INK)
    if grid:
        ax.grid(axis=grid, color=GRID, lw=0.5, ls=(0, (9, 3)))
        ax.set_axisbelow(True)


def clock(h):
    return "noon" if h == 12 else ("midnight" if h == 0 else f"{h % 12} {'a.m.' if h < 12 else 'p.m.'}")


def hour_axis(ax):
    ax.set_xticks([0, 6, 12, 18, 23], ["midnight", "6 a.m.", "noon", "6 p.m.", "11 p.m."])
    ax.set_xlim(-0.5, 23.5)


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=300)
    plt.close(fig)
    print("wrote", name)


# ----------------------------------------------------------------------------- EDA
def g_variance():
    V = N["V"]["within-day share %"].sort_values()
    fig, ax = plt.subplots(figsize=(W, H))
    y = np.arange(len(V))
    ax.barh(y, V.values, color=[RC.get(r, GRID) for r in V.index], height=.68)
    ax.set_yticks(y, V.index)
    for yi, (r, v) in zip(y, V.items()):
        if r in RC:
            ax.text(v + 1, yi, f"{v:.0f}%", va="center", fontsize=12, fontweight="bold", color=RC[r])
    ax.set_xlim(0, 70)
    ax.set_xticks([])
    ax.tick_params(axis="y", length=0, labelsize=10)
    for sp in ("bottom", "left"):
        ax.spines[sp].set_visible(False)
    frame(fig, "% of hourly carbon-intensity variance that falls within a day · 13 EIA regions, 2023 – 2025")
    save(fig, "g_variance")


def profile_chart(region, years, name, subtitle, offsets=((0, -20), (0, -20))):
    prof = N["prof"]
    fig, ax = plt.subplots(figsize=(W, H))
    for y, col, lw, off in zip(years, [GRID, RC[region]], [2, 3], offsets):
        p = prof.loc[(region, y)]
        ax.plot(p.index, p.values, color=col, lw=lw)
        lo = p.idxmin()
        ax.scatter([lo], [p[lo]], s=55, color=col, zorder=4)
        ax.annotate(f"{y}: cleanest at {clock(lo)}", (lo, p[lo]), xytext=off, ha="left" if off[0] > 0 else "center",
                    textcoords="offset points", fontsize=11, color=col if col != GRID else GREY,
                    fontweight="bold")
    hour_axis(ax)
    lo_all = min(prof.loc[(region, y)].min() for y in years)
    ax.set_ylim(lo_all - 30, None)
    ax.set_ylabel("kg CO₂ / MWh")
    base(ax)
    frame(fig, subtitle)
    save(fig, name)


def g_acf():
    ac = N["ac"]
    fig, ax = plt.subplots(figsize=(W, H))
    ax.axvspan(0, 23.5, color=LIGHT, zorder=0)
    ax.text(12, 0.08, "not known\nthe day before", ha="center", fontsize=10, color=GREY)
    for r in N["FOCUS"]:
        ax.plot(range(len(ac[r])), ac[r], color=RC[r], lw=2)
        ax.scatter([24], [ac[r][24]], s=55, color=RC[r], zorder=4)
        ax.annotate(f"{ac[r][24]:.2f}", (24, ac[r][24]), xytext=(-8, 10), textcoords="offset points", ha="right",
                    fontsize=11, fontweight="bold", color=RC[r])
        ax.text(len(ac[r]) + 2, ac[r][-1], RN[r], va="center", fontsize=11, fontweight="bold", color=RC[r])
    ax.set_xticks([0, 24, 48, 72, 96, 120, 144, 168], ["0", "24 h", "48 h", "72 h", "96 h", "120 h", "144 h", "168 h"])
    ax.set_xlim(0, 222)
    ax.set_ylim(0, 1.03)
    ax.set_ylabel("autocorrelation")
    base(ax)
    frame(fig, "Autocorrelation of hourly carbon intensity by lag · training period 2023 – 2024")
    save(fig, "g_acf")


def g_demand():
    c = N["corr_hour"]
    fig, ax = plt.subplots(figsize=(W, H))
    for r in N["FOCUS"]:
        ax.plot(c.index, c[r], color=RC[r], lw=2.5, marker="o", ms=4)
        ax.text(23.6, c[r].iloc[-1], RN[r], color=RC[r], va="center", fontsize=11, fontweight="bold")
    hour_axis(ax)
    ax.set_xlim(-0.5, 27)
    ax.set_ylim(0, 1)
    ax.set_ylabel("correlation")
    base(ax)
    frame(fig, "Correlation of carbon intensity with EIA's day-ahead demand forecast, within each hour · 2023 – 2024")
    save(fig, "g_demand")


# ----------------------------------------------------------------------------- pipeline: scoring one day
def g_score_day():
    ev7, fixed = N["ev7"], N["fixed7"]
    day = pd.Timestamp("2025-03-19")
    d = ev7[ev7.date == day].set_index("hour")
    h_r = int(d.p_ridge.idxmin())
    fig, ax = plt.subplots(figsize=(W, H))
    ax.plot(d.index, d.ci, color=INK, lw=2.5, label="actual")
    ax.plot(d.index, d.p_ridge, color=TERRA, lw=2, ls=(0, (4, 2)), label="forecast made the day before")
    ax.axhline(d.ci.mean(), color=GRID, lw=1.2)
    ax.text(0, d.ci.mean() - 6, f"random hour (day's average): {d.ci.mean():.0f}", ha="left", va="top", fontsize=11,
            color=GREY)
    ax.scatter([fixed], [d.ci[fixed]], s=70, color=GREY, zorder=5)
    ax.annotate(f"fixed 10 a.m. rule: {d.ci[fixed]:.0f}", (fixed, d.ci[fixed]), xytext=(-12, 0),
                textcoords="offset points", ha="right", va="center", fontsize=11, fontweight="bold", color=GREY)
    ax.scatter([h_r], [d.ci[h_r]], s=70, color=TERRA, zorder=5)
    ax.annotate(f"model's pick, noon: {d.ci[h_r]:.0f} (the day's cleanest)", (h_r, d.ci[h_r]), xytext=(12, -14),
                textcoords="offset points", ha="left", va="center", fontsize=11, fontweight="bold", color=TERRA)
    hour_axis(ax)
    ax.set_ylim(d.ci.min() - 40, None)
    ax.set_ylabel("kg CO₂ / MWh")
    ax.legend(loc="upper left", fontsize=10)
    base(ax)
    frame(fig, f"Texas (ERCOT), {day:%-d %B %Y}, an example day from the validation year · ridge fit on 2023 – 2024")
    save(fig, "g_score_day")


# ----------------------------------------------------------------------------- results
def grouped_bars(values, labels, fmt, xlabel, name, subtitle, highlight="ridge", ref=None, xmax=None):
    """values: {region: {model: value}} drawn as one panel, regions side by side."""
    fig, ax = plt.subplots(figsize=(W, H))
    x0, ticks, tick_lab = 0, [], []
    for r in N["FOCUS"]:
        for m in labels:
            v = values[r][m]
            col = RC[r] if m == highlight else (GREY if m.startswith("fixed") else GRID)
            ax.bar(x0, v, color=col, width=.75)
            ax.text(x0, v + (xmax or max(max(d.values()) for d in values.values())) * .02, fmt(v), ha="center",
                    fontsize=12 if m == highlight else 11, fontweight="bold" if m == highlight else "normal",
                    color=RC[r] if m == highlight else GREY)
            ticks.append(x0)
            tick_lab.append(m)
            x0 += 1
        ax.text(x0 - 1 - (len(labels) - 1) / 2, -0.17, RN[r], transform=ax.get_xaxis_transform(), ha="center",
                fontsize=12, fontweight="bold", color=RC[r])
        x0 += 0.8
    if ref is not None:
        ax.axhline(ref, color=INK, lw=0.8, ls=(0, (4, 2)))
    ax.set_xticks(ticks, tick_lab, fontsize=10)
    ax.tick_params(axis="x", length=0)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    if xmax:
        ax.set_ylim(0, xmax)
    top = max(max(d.values()) for d in values.values())
    ax.set_ylim(0, top * 1.13)
    base(ax, grid=None)
    frame(fig, subtitle)
    save(fig, name)


def g_mae():
    PM = N["PM"]
    vals = {r: PM.loc[N["REGION_LABEL"][r]].MAE.to_dict() for r in N["FOCUS"]}
    grouped_bars(vals, ["climatology", "persistence", "ridge"], lambda v: f"{v:.1f}", "MAE, kg CO₂/MWh",
                 "g_mae", "Mean absolute error on the test period, kg CO₂/MWh (lower is better) · Jan – Oct 2026")


def g_sched():
    SS = N["SS"]
    vals = {}
    for r in N["FOCUS"]:
        s = SS.loc[N["REGION_LABEL"][r], "share of oracle captured"] * 100
        vals[r] = {f"fixed {N['FIXED_HOUR'][r] % 12 or 12} {'a.m.' if N['FIXED_HOUR'][r] < 12 else 'p.m.'}":
                   s["fixed hour"], "persistence": s["persistence"], "ridge": s["ridge"]}
    fig, ax = plt.subplots(figsize=(W, H))
    x0 = 0
    for r in N["FOCUS"]:
        for m, v in vals[r].items():
            col = RC[r] if m == "ridge" else (GREY if m.startswith("fixed") else GRID)
            ax.bar(x0, v, color=col, width=.75)
            ax.text(x0, v + 2, f"{v:.0f}%", ha="center", fontsize=12 if m == "ridge" else 11,
                    fontweight="bold" if m == "ridge" else "normal", color=RC[r] if m == "ridge" else GREY)
            ax.text(x0, -4, m, ha="center", va="top", fontsize=10)
            x0 += 1
        ax.text(x0 - 2, -16, RN[r], ha="center", va="top", fontsize=12, fontweight="bold", color=RC[r])
        x0 += 0.8
    ax.axhline(100, color=INK, lw=0.8, ls=(0, (4, 2)))
    ax.text(x0 - 0.9, 101.5, "always picking the day's cleanest hour = 100%", ha="right", fontsize=10, color=GREY)
    ax.set_ylim(0, 122)
    ax.set_xlim(-0.6, x0 - 0.6)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    base(ax, grid=None)
    fig.get_layout_engine().set(h_pad=0.25)
    frame(fig, "Share of the best possible saving (vs a random hour) each rule captures · 301 test days per grid, Jan – Oct 2026")
    fig.get_layout_engine().set(rect=(0, 0.55 / H, 1, 1 - 0.50 / H))
    save(fig, "g_sched")


def g_season():
    t = N["TEST"]["TEX"]
    m = t.assign(ridge=(t.ci - t.p_ridge).abs(), pers=(t.ci - t.p_pers).abs()).groupby("month")[["ridge", "pers"]].mean()
    fig, ax = plt.subplots(figsize=(W, H))
    ax.axvspan(5.5, 9.5, color=LIGHT, zorder=0)
    ax.text(7.5, 74, "summer", ha="center", fontsize=11, color=GREY)
    ax.plot(m.index, m.pers, color=GREY, lw=2, ls=(0, (4, 2)))
    ax.plot(m.index, m.ridge, color=TERRA, lw=3)
    ax.text(1.6, 70, "persistence (copy yesterday)", va="bottom", fontsize=11, color=GREY)
    ax.text(1.1, 48, "ridge", va="top", fontsize=11, color=TERRA, fontweight="bold")
    ax.set_xticks(range(1, 11), ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct"])
    ax.set_ylim(0, 80)
    ax.set_ylabel("MAE, kg CO₂/MWh")
    base(ax)
    frame(fig, "Texas (ERCOT) · mean absolute error by month, test period Jan – Oct 2026")
    save(fig, "g_season")


# ----------------------------------------------------------------------------- appendix
def a_coefs():
    CB = N["CB"]
    est = {r: CB[N["REGION_LABEL"][r]] for r in N["FOCUS"]}
    order = pd.concat([est[r]["estimate"].abs() for r in N["FOCUS"]], axis=1).max(1).sort_values().index
    fig, ax = plt.subplots(figsize=(W, H))
    y = np.arange(len(order))
    for k, r in enumerate(N["FOCUS"]):
        e = est[r].loc[order]
        yy = y + (k - .5) * .36
        ax.errorbar(e.estimate, yy, xerr=[e.estimate - e["2.5%"], e["97.5%"] - e.estimate], fmt="o", ms=6,
                    color=RC[r], ecolor=RC[r], elinewidth=2, capsize=0, label=RN[r])
    ax.set_yticks(y, order, fontsize=10)
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_xlabel("kg CO₂/MWh per 1 standard deviation (dot = estimate, bar = 95% bootstrap interval)", fontsize=10)
    ax.legend(loc="lower right")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    base(ax, grid="x")
    ax.spines["bottom"].set_linewidth(0.5)
    frame(fig, "Ridge coefficients, fit on 2023 – 2025 · intervals from 300 block-bootstrap resamples of training weeks")
    save(fig, "a_coefs")


def g_cv_folds():
    folds = list(N["cv_folds"](N["G"]["TEX"]))
    SPL = N["SPLITS"]
    fig, ax = plt.subplots(figsize=(W, H))
    for i, (k, tr, va) in enumerate(folds):
        yv = len(folds) - i
        ax.barh(yv, (tr.date.max() - tr.date.min()).days + 1, left=tr.date.min(), color=GRID, height=.62)
        ax.barh(yv, (va.date.max() - va.date.min()).days + 1, left=va.date.min(), color=TERRA, height=.62)
        ax.text(pd.Timestamp("2022-12-20"), yv, k, ha="right", va="center", fontsize=10, color=GREY)
    ax.barh(-0.4, (SPL["test"][1] - SPL["test"][0]).days, left=SPL["test"][0], color=NAVY, height=.62)
    ax.text(SPL["test"][0] - pd.Timedelta(days=12), -0.4, "test: used once, at the end", ha="right", va="center",
            fontsize=11, fontweight="bold", color=NAVY)
    ax.text(pd.Timestamp("2023-03-01"), len(folds) + 0.75, "train (all earlier days)", fontsize=11, color=GREY, fontweight="bold")
    ax.text(pd.Timestamp("2024-01-05"), len(folds) + 0.75, "validate (next quarter)", fontsize=11, color=TERRA, fontweight="bold")
    ax.set_yticks([])
    ax.set_ylim(-1.1, len(folds) + 1.3)
    ax.set_xlim(pd.Timestamp("2022-10-01"), pd.Timestamp("2026-11-15"))
    ax.xaxis.set_major_locator(mpl.dates.YearLocator())
    ax.xaxis.set_major_formatter(mpl.dates.DateFormatter("%Y"))
    ax.spines["left"].set_visible(False)
    base(ax, grid=None)
    frame(fig, "Expanding-window cross-validation: 8 folds, each validating on one quarter of 2024 – 2025")
    save(fig, "g_cv_folds")


def a_besthour():
    BH = N["BH"]
    fig, axes = plt.subplots(1, 2, figsize=(W, H), sharey=True)
    for ax, r in zip(axes, N["FOCUS"]):
        M = BH[BH.region == r].pivot(index="year", columns="hour", values="pct")
        im = ax.imshow(M.values, aspect="auto", cmap=N["SEQ"], vmin=0, vmax=35)
        ax.set_yticks(range(len(M)), M.index)
        hour_axis(ax)
        ax.set_title(RN[r], color=RC[r], fontsize=12, fontweight="bold", loc="left", pad=10)
        for sp in ax.spines.values():
            sp.set_visible(False)
    cb = fig.colorbar(im, ax=axes, shrink=.85, pad=.01)
    cb.set_label("% of days", fontsize=10)
    cb.outline.set_visible(False)
    frame(fig, "Share of days on which each hour was the day's cleanest, by year · 2023 – Oct 2026", top=0.62)
    save(fig, "a_besthour")


if __name__ == "__main__":
    setup()
    g_variance()
    profile_chart("MIDA", [2023, 2026], "g_pjm_shift", "PJM · mean carbon intensity by local hour, kg CO₂/MWh · 2023 vs 2026 (Jan – Oct)")
    profile_chart("TEX", [2023, 2026], "g_texas_dip", offsets=((8, 14), (0, -20)), subtitle="Texas (ERCOT) · mean carbon intensity by local hour, kg CO₂/MWh · 2023 vs 2026 (Jan – Oct)")
    g_acf()
    g_demand()
    g_score_day()
    g_mae()
    g_sched()
    g_season()
    a_coefs()
    a_besthour()
    g_cv_folds()
