"""Static versions of the live graphs, for GitHub, the notebook and anyone without JavaScript."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

from .data import TWO_FEATURES
from .evaluate import auc, roc_points

RAIN, SNOW, INK, MUTED, GRID, ACCENT = "#2a78d6", "#b3262b", "#211a1a", "#625856", "#e6dcd9", "#8d1216"
WASH = LinearSegmentedColormap.from_list("rain_snow", ["#a9c9ef", "#f6f3f2", "#e3a9a7"])
STYLE = {
    "font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "axes.titlesize": 11, "axes.titleweight": "bold",
    "axes.spines.top": False, "axes.spines.right": False, "xtick.color": MUTED, "ytick.color": MUTED,
    "legend.frameon": False, "figure.facecolor": "white",
}
T, H = np.linspace(-3, 6, 181), np.linspace(45, 100, 111)


def _scatter(ax, df):
    rng = np.random.default_rng(0)
    for value, color, marker, name in ((0, RAIN, "o", "rain"), (1, SNOW, "D", "snow")):
        d = df[df["snow"] == value]
        ax.scatter(d["temp_c"] + rng.uniform(-.05, .05, len(d)), d["humidity_pct"] + rng.uniform(-.5, .5, len(d)),
                   s=9, color=color, marker=marker, alpha=.5, linewidths=0, label=name)
    ax.set(xlim=(-3, 6), ylim=(45, 100.8), xlabel="Temperature (°C)", ylabel="Relative humidity (%)")


def plot_hours(df, cut=None, ax=None):
    """The raw question: rain and snow hours by temperature and humidity."""
    with plt.rc_context(STYLE):
        ax = ax or plt.subplots(figsize=(6.4, 4.2), constrained_layout=True)[1]
        _scatter(ax, df)
        if cut is not None:
            ax.axvline(cut, color=INK, lw=2)
            ax.set_title(f"Say snow below {cut:g} °C")
        ax.legend(loc="lower right", markerscale=2)
        return ax.figure


def plot_map(model, df, title="", ax=None):
    """What a fitted two-measurement model says everywhere, with the hours on top."""
    with plt.rc_context(STYLE):
        ax = ax or plt.subplots(figsize=(6.4, 4.2), constrained_layout=True)[1]
        tt, hh = np.meshgrid(T, H)
        cells = pd.DataFrame({TWO_FEATURES[0]: tt.ravel(), TWO_FEATURES[1]: hh.ravel()})
        p = model.predict_proba(cells)[:, 1] if hasattr(model, "predict_proba") else model.predict(cells)
        p = p.reshape(tt.shape)
        ax.pcolormesh(T, H, p, cmap=WASH, vmin=0, vmax=1, shading="nearest", rasterized=True)
        if p.min() < .5 < p.max():
            ax.contour(T, H, (p > .5).astype(float), levels=[.5], colors=INK, linewidths=1.2)
        _scatter(ax, df)
        ax.set_title(title)
        return ax.figure


def plot_maps(models, df, titles):
    with plt.rc_context(STYLE):
        fig, axes = plt.subplots(1, len(models), figsize=(4.1 * len(models), 3.7), constrained_layout=True, sharey=True)
        for ax, model, title in zip(np.atleast_1d(axes), models, titles):
            plot_map(model, df, title, ax)
            ax.label_outer()
        return fig


def plot_curve(model, df):
    """A logistic curve on temperature only, against the share of snow hours in each half degree."""
    with plt.rc_context(STYLE):
        fig, ax = plt.subplots(figsize=(6.4, 4.0), constrained_layout=True)
        bins = (df["temp_c"] * 2).round() / 2
        g = df.groupby(bins)["snow"].agg(["mean", "size"])
        ax.scatter(g.index, g["mean"], s=g["size"] / 1.6, color="#b9aeb4", edgecolor="white", label="share of snow hours (size = hours)")
        ax.plot(T, model.predict_proba(pd.DataFrame({"temp_c": T}))[:, 1], color=ACCENT, lw=2.5, label="logistic curve")
        ax.grid(axis="y", color=GRID, lw=.7)
        ax.set(xlabel="Temperature (°C)", ylabel="Chance of snow", ylim=(-.05, 1.05))
        ax.legend(loc="upper right")
        return fig


def plot_bells(model, df):
    """The two bell curves Naive Bayes fits to each measurement."""
    with plt.rc_context(STYLE):
        fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.4), constrained_layout=True)
        for i, (ax, x, name) in enumerate(zip(axes, (T, H), ("Temperature (°C)", "Relative humidity (%)"))):
            for k, color, label in ((0, RAIN, "rain"), (1, SNOW, "snow")):
                m, v = model.theta_[k, i], model.var_[k, i]
                y = np.exp(-((x - m) ** 2) / (2 * v)) / np.sqrt(2 * np.pi * v)
                ax.plot(x, y, color=color, lw=2, label=label)
                ax.fill_between(x, y, color=color, alpha=.15, lw=0)
            ax.set(xlabel=name, yticks=[], ylim=(0, None))
        axes[0].set_ylabel("How common")
        axes[0].legend()
        return fig


def plot_roc(truth, prob, marks=(.2, .5, .8)):
    with plt.rc_context(STYLE):
        fig, ax = plt.subplots(figsize=(5.2, 4.3), constrained_layout=True)
        pts = np.array(roc_points(truth, prob, np.linspace(0, 1.001, 400)))
        ax.plot(pts[:, 0], pts[:, 1], color=ACCENT, lw=2.5)
        ax.plot([0, 1], [0, 1], color="#b9aeb4", lw=1.2, ls="--")
        for t, (x, y) in zip(marks, roc_points(truth, prob, marks)):
            ax.scatter([x], [y], s=55, color="white", edgecolor=INK, linewidth=2, zorder=5)
            ax.annotate(f"{t:.0%}", (x, y), xytext=(9, -12), textcoords="offset points")
        ax.set(xlabel="Rain hours wrongly called snow", ylabel="Snow hours caught", title=f"Area under the curve: {auc(truth, prob):.3f}")
        return fig


def plot_split(rows, floor):
    """rows: [{name, random, winters}]. One pair of bars for each set of inputs."""
    with plt.rc_context(STYLE):
        fig, ax = plt.subplots(figsize=(7.4, 3.3), constrained_layout=True)
        y = np.arange(len(rows))[::-1]
        for key, dy, color, label in (("random", .19, "#b9aeb4", "tested on random hours"), ("winters", -.19, ACCENT, "tested on unseen winters")):
            ax.barh(y + dy, [r[key] for r in rows], height=.34, color=color, label=label)
            for yy, r in zip(y + dy, rows):
                ax.text(r[key] + .008, yy, f"{r[key]:.1%}", va="center", fontsize=9, color=INK)
        ax.axvline(floor, color=INK, ls="--", lw=1.2)
        ax.text(floor - .008, len(rows) - .42, 'always "rain"', ha="right", fontsize=9, color=MUTED)
        ax.set(yticks=y, yticklabels=[r["name"] for r in rows], xlim=(0, 1.08), ylim=(-.5, len(rows) - .2), xlabel="Hours classified correctly")
        ax.legend(loc="upper center", bbox_to_anchor=(.45, -.2), ncols=2)
        return fig


def plot_compare(rows):
    with plt.rc_context(STYLE):
        fig, ax = plt.subplots(figsize=(7.4, 3.9), constrained_layout=True)
        y = np.arange(len(rows))[::-1]
        ax.hlines(y, [min(r["random"], r["winters"]) for r in rows], [max(r["random"], r["winters"]) for r in rows], color="#b9aeb4", lw=2)
        ax.scatter([r["random"] for r in rows], y, s=52, color="white", edgecolor=INK, linewidth=1.8, zorder=3, label="tested on random hours")
        ax.scatter([r["winters"] for r in rows], y, s=58, color=ACCENT, zorder=4, label="tested on unseen winters")
        ax.grid(axis="x", color=GRID, lw=.7)
        ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
        ax.set(yticks=y, yticklabels=[r["name"] for r in rows], xlim=(.89, .94), xlabel="Hours classified correctly (the axis starts at 89%)")
        ax.legend(loc="upper center", bbox_to_anchor=(.4, -.16), ncols=2)
        return fig
