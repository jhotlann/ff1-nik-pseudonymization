import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch

from common import RESULTS, demo_key
from pseudonym import NikPseudonymizer

WIDTH = 3.25
INK = "#222222"
BLUE = "#e3eefb"
GRAY = "#f4f4f4"
NIK = "9901014506900001"

plt.rcParams.update({"font.family": "Times New Roman", "font.size": 8, "mathtext.fontset": "stix"})


def canvas(height):
    fig, ax = plt.subplots(figsize=(WIDTH, height))
    ax.set_position([0, 0, 1, 1])
    ax.set_xlim(0, WIDTH)
    ax.set_ylim(0, height)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text, fill=GRAY):
    corner = (x - w / 2, y - h / 2)
    style = "round,pad=0,rounding_size=0.04"
    ax.add_patch(FancyBboxPatch(corner, w, h, boxstyle=style, fc=fill, ec=INK, lw=0.7))
    ax.text(x, y, text, ha="center", va="center", color=INK, linespacing=1.25)


def arrow(ax, *points):
    xs, ys = zip(*points)
    ax.plot(xs, ys, color=INK, lw=0.7, solid_capstyle="butt")
    style = {
        "arrowstyle": "-|>",
        "lw": 0.7,
        "color": INK,
        "mutation_scale": 7,
        "shrinkA": 0,
        "shrinkB": 0,
    }
    ax.annotate("", points[-1], points[-2], arrowprops=style)


def save(fig, name):
    fig.savefig(RESULTS / f"{name}.png", dpi=300)
    fig.savefig(RESULTS / f"{name}.pdf")


def draw_ff1_round():
    fig, ax = canvas(2.25)
    left, mid, right = 0.75, 1.62, 2.5

    box(ax, left, 2.05, 0.9, 0.26, "$A_i$  ($m$ digits)")
    box(ax, right, 2.05, 0.9, 0.26, "$B_i$")
    box(ax, mid, 1.35, 0.62, 0.36, "$F_K$\n(AES)", BLUE)
    box(ax, left, 0.2, 0.9, 0.26, "$A_{i+1} = B_i$")
    box(ax, right, 0.2, 0.9, 0.26, "$B_{i+1} = C$")
    ax.add_patch(Circle((left, 1.35), 0.1, fc="white", ec=INK, lw=0.7))

    arrow(ax, (left, 1.92), (left, 1.45))
    arrow(ax, (right, 1.35), (mid + 0.31, 1.35))
    arrow(ax, (mid - 0.31, 1.35), (left + 0.1, 1.35))
    arrow(ax, (mid, 1.82), (mid, 1.53))
    arrow(ax, (right, 1.92), (right, 0.95), (left, 0.45), (left, 0.33))
    arrow(ax, (left, 1.25), (left, 0.95), (right, 0.45), (right, 0.33))

    ax.text(left, 1.345, "+", ha="center", va="center", fontsize=9)
    ax.text(left - 0.14, 1.35, "mod $10^m$", ha="right", va="center", fontsize=7.5)
    ax.text((mid + left - 0.21) / 2, 1.39, "$y$", ha="center", va="bottom")
    ax.text(mid, 1.84, "$n$, tweak $T$, round $i$", ha="center", va="bottom", fontsize=7.5)
    ax.text(left + 0.06, 1.1, "$C$", ha="left", va="center")
    save(fig, "fig_ff1_round")


def draw_scheme():
    ps = NikPseudonymizer(demo_key("master"))
    fig, ax = canvas(2.75)
    center = WIDTH / 2

    box(ax, center, 2.5, 2.5, 0.38, f"Data custodian, holds secret key $K$\nNIK  {NIK}", BLUE)
    for x, dataset in ((0.82, "RS_A"), (2.43, "KAMPUS_B")):
        arrow(ax, (x, 2.31), (x, 1.93))
        box(ax, x, 1.75, 1.4, 0.36, f"FF1 encryption\n$T$ = A|{dataset}")
        arrow(ax, (x, 1.57), (x, 1.24))
        box(ax, x, 1.02, 1.4, 0.44, f"Dataset {dataset}\n{ps.full(NIK, dataset)}")
        arrow(ax, (x, 0.8), (x, 0.47))
    note = "Researchers can join tables within one dataset,\nbut cannot match pseudonyms across datasets"
    box(ax, center, 0.28, 3.0, 0.38, note)
    save(fig, "fig_scheme")


if __name__ == "__main__":
    draw_ff1_round()
    draw_scheme()
