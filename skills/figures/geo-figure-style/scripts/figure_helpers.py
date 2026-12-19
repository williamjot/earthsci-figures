"""Small matplotlib helpers for the geo-figure-style skill (self-contained).

    exec(open("<skill dir>/scripts/figure_helpers.py").read())
    apply_figure_style()            # before plotting

Functions: apply_figure_style, set_frame, panel_letter, focal_palette,
strip_with_median, end_of_line_labels, panel_crops.
"""
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt


def apply_figure_style(*, frame="open", font=None, sizes=(8, 7, 6), grid=False, dpi=300):
    """Role-mapped font ladder (base, annotation/legend, ticks), outward ticks,
    frameless legends, 300-dpi saving. frame: 'open' (left+bottom spines) or 'box'."""
    base, mid, small = sizes
    rc = {
        "font.size": base, "axes.titlesize": base, "axes.labelsize": base,
        "legend.fontsize": mid, "xtick.labelsize": small, "ytick.labelsize": small,
        "axes.titleweight": "regular", "axes.titlelocation": "left",
        "xtick.direction": "out", "ytick.direction": "out",
        "legend.frameon": False, "axes.grid": grid,
        "savefig.dpi": dpi, "savefig.bbox": "tight", "figure.dpi": 100,
        "axes.spines.top": frame == "box", "axes.spines.right": frame == "box",
        "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
    }
    if font:
        rc["font.family"] = "sans-serif"
        rc["font.sans-serif"] = [font] + list(mpl.rcParams["font.sans-serif"])
    mpl.rcParams.update(rc)
    return rc


def set_frame(ax, style="open"):
    """'open' = left+bottom spines; 'box' = all four (e.g. petrology convention, with
    ticks on all sides); 'none' = no spines."""
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(style == "box" or (style == "open" and side in ("left", "bottom")))
    if style == "box":
        ax.tick_params(top=True, right=True, direction="in", which="both")
    return ax


def panel_letter(ax, letter, dx=-0.18, dy=1.02, case="lower", fontsize=None):
    """Bold panel letter top-left, outside the axes box."""
    text = letter.lower() if case == "lower" else letter.upper()
    size = fontsize or mpl.rcParams["font.size"] + 2
    return ax.text(dx, dy, text, transform=ax.transAxes, fontsize=size,
                   fontweight="bold", va="bottom", ha="left")


def focal_palette(labels, focal, focal_color="#c0392b", other="#9e9e9e"):
    """Map labels to colours: the focal label saturated, all others one muted grey."""
    return {lab: (focal_color if lab == focal else other) for lab in labels}


def strip_with_median(ax, groups, values, colors=None, jitter=0.12, seed=0):
    """Jittered strip of raw values per group with a median tick.
    groups: list of names; values: list of 1-D arrays (same order)."""
    rng = np.random.default_rng(seed)
    for i, (g, v) in enumerate(zip(groups, values)):
        v = np.asarray(v, float)
        v = v[np.isfinite(v)]
        c = (colors or {}).get(g, "0.3") if isinstance(colors, dict) else (colors[i] if colors else "0.3")
        ax.scatter(i + rng.uniform(-jitter, jitter, v.size), v, s=12, color=c, alpha=0.8, lw=0, zorder=2)
        if v.size:
            ax.hlines(np.median(v), i - 0.25, i + 0.25, color="k", lw=1.2, zorder=3)
    ax.set_xticks(range(len(groups)), [f"{g}\n(n={len(np.asarray(v))})" for g, v in zip(groups, values)])
    ax.margins(x=0.08)
    return ax


def end_of_line_labels(ax, xs, ys, labels, colors=None, dx=0.01, fontsize=None):
    """Direct labels at the right end of each line instead of a legend box."""
    x0, x1 = ax.get_xlim()
    out = []
    for i, (x, y, lab) in enumerate(zip(xs, ys, labels)):
        c = colors[i] if colors else "k"
        out.append(ax.text(x[-1] + dx * (x1 - x0), y[-1], lab, color=c, va="center",
                           fontsize=fontsize or mpl.rcParams["legend.fontsize"]))
    return out


def panel_crops(fig, dpi=None, pad_px=6):
    """Pixel boxes (left, upper, right, lower) of each axes in the PNG written by
    fig.savefig(path) with the current rcParams (handles savefig.bbox='tight').
    Keys are 'a', 'b', ... in axes order."""
    dpi = dpi or mpl.rcParams["savefig.dpi"]
    if dpi == "figure":
        dpi = fig.dpi
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    if mpl.rcParams["savefig.bbox"] == "tight":
        fb = fig.get_tightbbox(r).padded(mpl.rcParams["savefig.pad_inches"])
        ox, oy, W, H = fb.x0, fb.y0, fb.width, fb.height
    else:
        W, H = fig.get_size_inches(); ox = oy = 0.0
    boxes = {}
    for i, ax in enumerate(fig.axes):
        bb = ax.get_tightbbox(r).transformed(fig.dpi_scale_trans.inverted())
        x0, x1 = (bb.x0 - ox) * dpi, (bb.x1 - ox) * dpi
        y0, y1 = (H - (bb.y1 - oy)) * dpi, (H - (bb.y0 - oy)) * dpi
        boxes[chr(97 + i)] = (max(0, int(x0 - pad_px)), max(0, int(y0 - pad_px)),
                              min(int(W * dpi), int(x1 + pad_px)), min(int(H * dpi), int(y1 + pad_px)))
    return boxes
