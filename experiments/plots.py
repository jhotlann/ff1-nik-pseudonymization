import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from common import RESULTS

BLUE = "#2a78d6"
INK = "#222222"
GRID = "#dddddd"

plt.rcParams.update({
    "font.family": "Times New Roman",
    "font.size": 8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
})


def bar_chart(names, values, labels, xlabel, xlim, filename, errors=None, log=False):
    fig, ax = plt.subplots(figsize=(3.5, 0.27 * len(names) + 0.55))
    error_style = {"ecolor": INK, "elinewidth": 0.8, "capsize": 2}
    ax.barh(names, values, height=0.6, color=BLUE, xerr=errors, error_kw=error_style)
    ax.invert_yaxis()
    if log:
        ax.set_xscale("log")
    ax.set_xlim(*xlim)

    ends = values if errors is None else values + errors
    for i, (end, label) in enumerate(zip(ends, labels)):
        ax.annotate(label, (end, i), xytext=(4, 0), textcoords="offset points", va="center", color=INK)

    ax.set_xlabel(xlabel)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, linewidth=0.5)
    ax.set_axisbelow(True)
    fig.tight_layout(pad=0.3)
    fig.savefig(RESULTS / f"{filename}.png", dpi=300)
    fig.savefig(RESULTS / f"{filename}.pdf")


def plot_linkability():
    df = pd.read_csv(RESULTS / "e3_linkability.csv")
    bar_chart(
        df["method"],
        df["recall_pct"],
        [f"{v:.0f}%" for v in df["recall_pct"]],
        "Common people linked across datasets (%)",
        (0, 118),
        "fig_e3_linkability",
    )


def plot_throughput():
    df = pd.read_csv(RESULTS / "e5_performance.csv")
    df = df[~df["method"].str.contains("reference")]
    bar_chart(
        df["method"],
        df["mean_per_s"],
        [f"{v / 1000:,.0f}k" for v in df["mean_per_s"]],
        "NIK per second (log scale, mean ± SD)",
        (1e3, df["mean_per_s"].max() * 4),
        "fig_e5_throughput",
        errors=df["sd_per_s"],
        log=True,
    )


if __name__ == "__main__":
    plot_linkability()
    plot_throughput()
